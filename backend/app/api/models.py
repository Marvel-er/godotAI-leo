from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional
import httpx
import logging
import json
from urllib.parse import urlparse
import ipaddress

from app.models.database import get_db, ModelConfig, User
from app.models.schemas import ModelProviderConfig, ModelProviderResponse
from app.services.auth_service import get_current_user

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/models", tags=["models"])

OPENAI_COMPATIBLE_PROVIDERS = [
    "openai", "deepseek", "moonshot", "zhipu", "groq", "together", "ollama", "custom"
]


@router.get("", response_model=List[ModelProviderResponse])
async def list_models(
    skip: int = Query(0, ge=0, description="跳过记录数"),
    limit: int = Query(100, ge=1, le=1000, description="返回记录数"),
    provider: Optional[str] = Query(None, description="按提供商筛选"),
    is_active: Optional[bool] = Query(None, description="按激活状态筛选"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(ModelConfig).where(ModelConfig.owner_id == current_user.id).order_by(ModelConfig.created_at.desc())
    
    if provider:
        query = query.where(ModelConfig.provider == provider)
    if is_active is not None:
        query = query.where(ModelConfig.is_active == is_active)
    
    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    configs = result.scalars().all()

    response = []
    for config in configs:
        response.append(ModelProviderResponse(
            id=str(config.id),
            provider=config.provider,
            model_name=config.model_name,
            api_base=config.api_base,
            is_active=config.is_active,
            temperature=config.temperature,
            max_tokens=config.max_tokens
        ))

    return response


@router.post("", response_model=ModelProviderResponse)
async def add_model(config: ModelProviderConfig, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    if config.provider not in OPENAI_COMPATIBLE_PROVIDERS:
        raise HTTPException(
            status_code=400, 
            detail=f"不支持的提供商: {config.provider}。支持的提供商: {', '.join(OPENAI_COMPATIBLE_PROVIDERS)}"
        )
    
    if config.provider != "ollama" and not config.api_key:
        raise HTTPException(status_code=400, detail="非Ollama提供商必须提供API密钥")

    result = await db.execute(
        select(ModelConfig).where(
            ModelConfig.provider == config.provider,
            ModelConfig.model_name == config.model_name,
            ModelConfig.owner_id == current_user.id,
        )
    )
    existing = result.scalar_one_or_none()

    if existing:
        existing.api_key = config.api_key.strip() if config.api_key else config.api_key
        existing.api_base = config.api_base.strip() if config.api_base else config.api_base
        existing.model_name = config.model_name.strip()
        existing.temperature = config.temperature
        existing.max_tokens = config.max_tokens
        existing.is_active = True
        await db.commit()
        await db.refresh(existing)
        saved_config = existing
    else:
        db_config = ModelConfig(
            provider=config.provider.strip(),
            api_key=config.api_key.strip() if config.api_key else config.api_key,
            api_base=config.api_base.strip() if config.api_base else config.api_base,
            model_name=config.model_name.strip(),
            temperature=config.temperature,
            max_tokens=config.max_tokens,
            is_active=True,
            owner_id=current_user.id,
        )
        db.add(db_config)
        await db.commit()
        await db.refresh(db_config)
        saved_config = db_config

    # 将该用户的其他所有模型设为非激活（确保单激活模型策略）
    await db.execute(
        ModelConfig.__table__.update()
        .where(ModelConfig.owner_id == current_user.id, ModelConfig.id != saved_config.id)
        .values(is_active=False)
    )
    await db.commit()

    return ModelProviderResponse(
        id=str(saved_config.id),
        provider=saved_config.provider,
        model_name=saved_config.model_name,
        api_base=saved_config.api_base,
        is_active=True,
        temperature=saved_config.temperature,
        max_tokens=saved_config.max_tokens
    )


@router.put("/{provider}/activate")
async def activate_model(provider: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    await db.execute(
        ModelConfig.__table__.update().values(is_active=False).where(ModelConfig.owner_id == current_user.id)
    )

    result = await db.execute(
        select(ModelConfig).where(ModelConfig.provider == provider, ModelConfig.owner_id == current_user.id)
    )
    config = result.scalar_one_or_none()
    if not config:
        raise HTTPException(status_code=404, detail="模型配置不存在")

    config.is_active = True
    await db.commit()

    return {"message": f"已激活 {provider} 模型"}


@router.delete("/by-id/{model_id}")
async def delete_model_by_id(model_id: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    result = await db.execute(
        select(ModelConfig).where(ModelConfig.id == model_id, ModelConfig.owner_id == current_user.id)
    )
    config = result.scalar_one_or_none()
    if not config:
        raise HTTPException(status_code=404, detail="模型配置不存在")

    model_name = config.model_name
    await db.delete(config)
    await db.commit()

    return {"message": f"已删除 {model_name} 模型配置"}


@router.put("/by-id/{model_id}/activate")
async def activate_model_by_id(model_id: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """按模型ID精确激活（避免同provider下多模型冲突）"""
    # 先将该用户所有模型设为非激活
    await db.execute(
        ModelConfig.__table__.update().values(is_active=False).where(ModelConfig.owner_id == current_user.id)
    )

    result = await db.execute(
        select(ModelConfig).where(ModelConfig.id == model_id, ModelConfig.owner_id == current_user.id)
    )
    config = result.scalar_one_or_none()
    if not config:
        raise HTTPException(status_code=404, detail="模型配置不存在")

    config.is_active = True
    await db.commit()

    return {"message": f"已激活 {config.model_name} 模型", "is_active": True}


@router.delete("/{provider}")
async def delete_model(provider: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    result = await db.execute(
        select(ModelConfig).where(ModelConfig.provider == provider, ModelConfig.owner_id == current_user.id)
    )
    config = result.scalar_one_or_none()
    if not config:
        raise HTTPException(status_code=404, detail="模型配置不存在")

    await db.delete(config)
    await db.commit()

    return {"message": f"已删除 {provider} 模型配置"}


@router.get("/available")
async def get_available_providers(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取当前用户的可用模型提供商列表"""
    result = await db.execute(
        select(ModelConfig).where(
            ModelConfig.owner_id == current_user.id,
            ModelConfig.is_active == True,
        )
    )
    configs = result.scalars().all()
    return [
        {
            "provider": c.provider,
            "model_name": c.model_name,
            "api_base": c.api_base,
            "is_active": c.is_active,
        }
        for c in configs
    ]


def _validate_test_url(url: str) -> bool:
    """Validate URL to prevent SSRF attacks"""
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ('http', 'https'):
            return False
        hostname = parsed.hostname
        if not hostname:
            return False
        # Block localhost and internal IPs
        blocked = ['localhost', '127.0.0.1', '0.0.0.0', '::1', '169.254.169.254']
        if hostname.lower() in blocked:
            return False
        try:
            ip = ipaddress.ip_address(hostname)
            if ip.is_private or ip.is_loopback or ip.is_link_local:
                return False
        except ValueError:
            # hostname is a domain name, not an IP - check for private ranges via resolution
            pass
        return True
    except Exception:
        return False


@router.post("/test")
async def test_model_connection(
    config: ModelProviderConfig,
    timeout: int = Query(15, ge=5, le=60, description="连接超时时间（秒）")
):
    if not _validate_test_url(config.api_base or ""):
        return {"success": False, "message": "API基础URL被安全策略阻止（不允许访问内网/本地地址）"}
    if config.provider not in OPENAI_COMPATIBLE_PROVIDERS:
        return {"success": False, "message": f"不支持的提供商: {config.provider}"}
    
    if config.provider != "ollama" and not config.api_key:
        return {"success": False, "message": "非Ollama提供商必须提供API密钥"}

    try:
        base_url = config.api_base.rstrip("/") if config.api_base else ""
        chat_url = f"{base_url}/chat/completions"

        headers = {
            "Authorization": f"Bearer {config.api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": config.model_name,
            "messages": [{"role": "user", "content": "hi"}],
            "max_tokens": 10,
        }

        async with httpx.AsyncClient(timeout=float(timeout)) as client:
            response = await client.post(chat_url, headers=headers, json=payload)

            if response.status_code == 200:
                data = response.json()
                model_name = data.get("model", config.model_name)
                return {
                    "success": True,
                    "message": "连接成功",
                    "model": model_name,
                }
            else:
                error_detail = _extract_error_detail(response)
                return {
                    "success": False,
                    "message": f"连接失败（状态码: {response.status_code}）: {error_detail}",
                }
    except httpx.TimeoutException:
        return {"success": False, "message": f"连接超时（{timeout}秒），请检查网络连接或增加超时时间"}
    except httpx.ConnectError:
        return {"success": False, "message": "无法连接到服务器，请检查API基础URL是否正确"}
    except httpx.InvalidURL:
        return {"success": False, "message": "API基础URL格式无效，请检查URL格式"}
    except Exception as e:
        logger.error(f"模型连接测试失败: {str(e)}", exc_info=True)
        return {"success": False, "message": "连接测试失败，请检查配置后重试"}


def _extract_error_detail(response) -> str:
    try:
        error_data = response.json()
        if isinstance(error_data, dict):
            error = error_data.get("error", {})
            if isinstance(error, dict):
                return error.get("message", str(error_data))
            return str(error)
        return str(error_data)[:200]
    except Exception:
        return response.text[:200]


@router.post("/batch/delete")
async def batch_delete_models(
    model_ids: List[str],
    db: AsyncSession = Depends(get_db)
):
    if not model_ids:
        raise HTTPException(status_code=400, detail="请提供要删除的模型ID列表")
    
    if len(model_ids) > 50:
        raise HTTPException(status_code=400, detail="单次最多删除50个模型配置")

    deleted_count = 0
    deleted_names = []
    
    for model_id in model_ids:
        result = await db.execute(
            select(ModelConfig).where(ModelConfig.id == model_id)
        )
        config = result.scalar_one_or_none()
        if config:
            deleted_names.append(config.model_name)
            await db.delete(config)
            deleted_count += 1

    await db.commit()

    return {
        "message": f"已删除 {deleted_count} 个模型配置",
        "deleted_count": deleted_count,
        "deleted_names": deleted_names
    }


@router.post("/batch/activate")
async def batch_activate_models(
    model_ids: List[str],
    db: AsyncSession = Depends(get_db)
):
    if not model_ids:
        raise HTTPException(status_code=400, detail="请提供要激活的模型ID列表")
    
    if len(model_ids) > 50:
        raise HTTPException(status_code=400, detail="单次最多激活50个模型配置")

    activated_count = 0
    activated_names = []
    
    for model_id in model_ids:
        result = await db.execute(
            select(ModelConfig).where(ModelConfig.id == model_id)
        )
        config = result.scalar_one_or_none()
        if config:
            config.is_active = True
            activated_names.append(config.model_name)
            activated_count += 1

    await db.commit()

    return {
        "message": f"已激活 {activated_count} 个模型配置",
        "activated_count": activated_count,
        "activated_names": activated_names
    }


@router.get("/presets")
async def get_model_presets():
    return [
        {
            "name": "OpenAI GPT-4",
            "provider": "openai",
            "model_name": "gpt-4",
            "api_base": "https://api.openai.com/v1",
            "temperature": 0.7,
            "max_tokens": 4096,
            "description": "OpenAI GPT-4 模型"
        },
        {
            "name": "OpenAI GPT-3.5 Turbo",
            "provider": "openai",
            "model_name": "gpt-3.5-turbo",
            "api_base": "https://api.openai.com/v1",
            "temperature": 0.7,
            "max_tokens": 4096,
            "description": "OpenAI GPT-3.5 Turbo 模型"
        },
        {
            "name": "DeepSeek Chat",
            "provider": "deepseek",
            "model_name": "deepseek-chat",
            "api_base": "https://api.deepseek.com/v1",
            "temperature": 0.7,
            "max_tokens": 4096,
            "description": "DeepSeek Chat 模型"
        },
        {
            "name": "Moonshot Kimi",
            "provider": "moonshot",
            "model_name": "moonshot-v1-8k",
            "api_base": "https://api.moonshot.cn/v1",
            "temperature": 0.7,
            "max_tokens": 4096,
            "description": "Moonshot Kimi 模型"
        },
        {
            "name": "Ollama Gemma3",
            "provider": "ollama",
            "model_name": "gemma3:4b",
            "api_base": "http://localhost:11434/v1",
            "temperature": 0.7,
            "max_tokens": 4096,
            "description": "本地 Ollama Gemma3 模型"
        },
        {
            "name": "Ollama Qwen3.5",
            "provider": "ollama",
            "model_name": "qwen3.5:latest",
            "api_base": "http://localhost:11434/v1",
            "temperature": 0.7,
            "max_tokens": 4096,
            "description": "本地 Ollama Qwen3.5 模型"
        }
    ]


@router.post("/export")
async def export_model_configs(
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(ModelConfig).order_by(ModelConfig.created_at.desc()))
    configs = result.scalars().all()

    export_data = []
    for config in configs:
        export_data.append({
            "provider": config.provider,
            "model_name": config.model_name,
            "api_base": config.api_base,
            "temperature": config.temperature,
            "max_tokens": config.max_tokens,
            "is_active": config.is_active
        })

    return {
        "configs": export_data,
        "count": len(export_data),
        "export_time": func.now()
    }


@router.post("/import")
async def import_model_configs(
    configs: List[ModelProviderConfig],
    db: AsyncSession = Depends(get_db)
):
    if len(configs) > 100:
        raise HTTPException(status_code=400, detail="单次最多导入100个模型配置")

    imported_count = 0
    skipped_count = 0
    errors = []

    for config in configs:
        try:
            if config.provider not in OPENAI_COMPATIBLE_PROVIDERS:
                errors.append(f"不支持的提供商: {config.provider}")
                skipped_count += 1
                continue

            result = await db.execute(
                select(ModelConfig).where(
                    ModelConfig.provider == config.provider,
                    ModelConfig.model_name == config.model_name
                )
            )
            existing = result.scalar_one_or_none()

            if existing:
                existing.api_key = config.api_key
                existing.api_base = config.api_base
                existing.temperature = config.temperature
                existing.max_tokens = config.max_tokens
            else:
                db_config = ModelConfig(
                    provider=config.provider,
                    api_key=config.api_key,
                    api_base=config.api_base,
                    model_name=config.model_name,
                    temperature=config.temperature,
                    max_tokens=config.max_tokens,
                    is_active=False
                )
                db.add(db_config)

            imported_count += 1
        except Exception as e:
            errors.append(f"导入配置失败: {str(e)}")
            skipped_count += 1

    await db.commit()

    return {
        "message": f"导入完成: 成功 {imported_count} 个，跳过 {skipped_count} 个",
        "imported_count": imported_count,
        "skipped_count": skipped_count,
        "errors": errors
    }
