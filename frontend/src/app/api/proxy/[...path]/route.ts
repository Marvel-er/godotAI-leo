import { NextRequest, NextResponse } from 'next/server';

const BACKEND_URL = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000/api';

export const runtime = 'nodejs';
export const dynamic = 'force-dynamic';
export const maxDuration = 300;

async function proxyRequest(
  request: NextRequest,
  { params }: { params: { path: string[] } },
  method: string
) {
  const { path } = params;
  const searchParams = request.nextUrl.searchParams.toString();
  const targetUrl = `${BACKEND_URL}/${path.join('/')}${searchParams ? '?' + searchParams : ''}`;

  const headers: Record<string, string> = {};
  request.headers.forEach((value, key) => {
    const k = key.toLowerCase();
    if (!['host', 'connection', 'transfer-encoding', 'keep-alive'].includes(k)) {
      headers[key] = value;
    }
  });
  headers['Accept-Encoding'] = 'identity';

  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 5 * 60 * 1000);

    const response = await fetch(targetUrl, {
      method,
      headers,
      body: method !== 'GET' && method !== 'DELETE' ? await request.text() : undefined,
      cache: 'no-store',
      duplex: 'half',
      signal: controller.signal,
    } as any);

    clearTimeout(timeoutId);

    const contentType = response.headers.get('content-type') || '';

    if (contentType.includes('text/event-stream')) {
      const reader = response.body?.getReader();
      if (!reader) {
        return new NextResponse('No stream reader', { status: 502 });
      }

      let closed = false;
      const stream = new ReadableStream({
        async start(controller) {
          try {
            while (!closed) {
              const { done, value } = await reader.read();
              if (done) break;
              if (value && value.length > 0) {
                controller.enqueue(value);
              }
            }
          } catch (error: any) {
            if (error?.name === 'AbortError') {
              console.log('[Proxy SSE] Client aborted stream');
            } else {
              console.error('[Proxy SSE] Stream error:', error);
              try {
                const errorMsg = `data: 错误：服务器连接中断\n\n`;
                controller.enqueue(new TextEncoder().encode(errorMsg));
              } catch {}
            }
          } finally {
            closed = true;
            try {
              controller.close();
            } catch {}
          }
        },
        cancel() {
          closed = true;
          try {
            controller.abort();
          } catch {}
        },
      });

      return new NextResponse(stream, {
        status: response.status,
        headers: {
          'Content-Type': 'text/event-stream; charset=utf-8',
          'Cache-Control': 'no-cache, no-transform, must-revalidate',
          'Connection': 'keep-alive',
          'X-Accel-Buffering': 'no',
          'X-Content-Type-Options': 'nosniff',
          'Access-Control-Allow-Origin': '*',
        },
      });
    }

    // 二进制响应（PDF、图片、文件下载等）：直接传递 ArrayBuffer，避免 text() 解码损坏
    const isBinary =
      contentType.includes('application/pdf') ||
      contentType.includes('application/octet-stream') ||
      contentType.includes('image/') ||
      contentType.includes('audio/') ||
      contentType.includes('video/') ||
      contentType.includes('application/zip') ||
      contentType.startsWith('text/') === false && !contentType.includes('json') && !contentType.includes('xml');

    if (isBinary) {
      const buffer = await response.arrayBuffer();
      const proxyHeaders: Record<string, string> = {
        'Access-Control-Allow-Origin': '*',
      };
      // 透传内容类型、长度、文件名等关键头
      const passthrough = ['content-type', 'content-length', 'content-disposition', 'content-range', 'accept-ranges'];
      passthrough.forEach(k => {
        const v = response.headers.get(k);
        if (v) proxyHeaders[k] = v;
      });
      return new NextResponse(buffer, {
        status: response.status,
        headers: proxyHeaders,
      });
    }

    const text = await response.text();
    return new NextResponse(text, {
      status: response.status,
      headers: {
        'Content-Type': response.headers.get('Content-Type') || 'application/json',
        'Access-Control-Allow-Origin': '*',
      },
    });
  } catch (error: any) {
    console.error('Proxy error:', error);
    if (error?.name === 'AbortError') {
      return NextResponse.json(
        { error: '请求超时', detail: 'Request timeout after 5 minutes' },
        { status: 504 }
      );
    }
    return NextResponse.json(
      { error: '代理请求失败', detail: String(error) },
      { status: 502 }
    );
  }
}

export async function GET(request: NextRequest, params: { params: { path: string[] } }) {
  return proxyRequest(request, params, 'GET');
}

export async function POST(request: NextRequest, params: { params: { path: string[] } }) {
  return proxyRequest(request, params, 'POST');
}

export async function PUT(request: NextRequest, params: { params: { path: string[] } }) {
  return proxyRequest(request, params, 'PUT');
}

export async function DELETE(request: NextRequest, params: { params: { path: string[] } }) {
  return proxyRequest(request, params, 'DELETE');
}

export async function PATCH(request: NextRequest, params: { params: { path: string[] } }) {
  return proxyRequest(request, params, 'PATCH');
}

export async function OPTIONS() {
  return new NextResponse(null, {
    status: 200,
    headers: {
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, PATCH, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type, Authorization',
      'Access-Control-Max-Age': '86400',
    },
  });
}