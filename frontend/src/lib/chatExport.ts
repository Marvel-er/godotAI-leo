/**
 * 项目问答导出工具 - 支持 PDF 和 Markdown 格式
 */

interface ExportMessage {
  role: 'user' | 'assistant';
  content: string;
  timestamp?: string;
}

/**
 * 生成默认文件名
 */
export function generateExportFilename(projectName: string, ext: string): string {
  const now = new Date();
  const pad = (n: number) => n.toString().padStart(2, '0');
  const date = `${now.getFullYear()}${pad(now.getMonth() + 1)}${pad(now.getDate())}`;
  const time = `${pad(now.getHours())}${pad(now.getMinutes())}${pad(now.getSeconds())}`;
  return `${projectName}_问答记录_${date}_${time}.${ext}`;
}

/**
 * 导出为 Markdown 格式
 */
export function exportToMarkdown(messages: ExportMessage[], projectName: string): void {
  const lines: string[] = [];
  lines.push(`# ${projectName} - 项目问答记录\n`);
  lines.push(`导出时间：${new Date().toLocaleString('zh-CN')}\n`);
  lines.push('---\n');

  messages.forEach((msg, index) => {
    const timeStr = msg.timestamp
      ? new Date(msg.timestamp).toLocaleString('zh-CN')
      : '';
    const roleLabel = msg.role === 'user' ? '用户提问' : 'AI 助手回答';
    const emoji = msg.role === 'user' ? '❓' : '🤖';

    lines.push(`## ${emoji} ${roleLabel}${timeStr ? ` (${timeStr})` : ''}\n`);
    lines.push(`${msg.content}\n`);
    if (index < messages.length - 1) {
      lines.push('---\n');
    }
  });

  const content = lines.join('\n');
  const blob = new Blob([content], { type: 'text/markdown;charset=utf-8' });
  downloadBlob(blob, generateExportFilename(projectName, 'md'));
}

/**
 * 导出为 PDF 格式（使用浏览器打印功能）
 */
export function exportToPDF(messages: ExportMessage[], projectName: string): void {
  const printWindow = window.open('', '_blank');
  if (!printWindow) {
    throw new Error('无法打开打印窗口，请检查浏览器弹窗设置');
  }

  const styles = `
    <style>
      * { margin: 0; padding: 0; box-sizing: border-box; }
      body { 
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "PingFang SC", "Microsoft YaHei", sans-serif;
        line-height: 1.6; 
        color: #333; 
        padding: 40px; 
        max-width: 900px; 
        margin: 0 auto; 
      }
      .header { 
        text-align: center; 
        margin-bottom: 30px; 
        padding-bottom: 20px; 
        border-bottom: 2px solid #478cbf; 
      }
      .header h1 { 
        font-size: 24px; 
        color: #478cbf; 
        margin-bottom: 8px; 
      }
      .header .meta { 
        font-size: 13px; 
        color: #666; 
      }
      .message { 
        margin-bottom: 24px; 
        page-break-inside: avoid; 
      }
      .message-header { 
        display: flex; 
        align-items: center; 
        gap: 8px; 
        margin-bottom: 8px; 
      }
      .role-badge { 
        display: inline-block; 
        padding: 2px 10px; 
        border-radius: 4px; 
        font-size: 13px; 
        font-weight: 600; 
      }
      .role-badge.user { 
        background: #e3f2fd; 
        color: #1976d2; 
      }
      .role-badge.assistant { 
        background: #e8f5e9; 
        color: #388e3c; 
      }
      .timestamp { 
        font-size: 12px; 
        color: #999; 
      }
      .content { 
        padding: 16px; 
        border-radius: 8px; 
        font-size: 14px; 
        white-space: pre-wrap; 
        word-break: break-word; 
      }
      .content.user { 
        background: #f5f5f5; 
        border-left: 3px solid #478cbf; 
      }
      .content.assistant { 
        background: #fafafa; 
        border-left: 3px solid #4caf50; 
      }
      .content code { 
        background: #eee; 
        padding: 2px 5px; 
        border-radius: 3px; 
        font-size: 13px; 
      }
      .content pre { 
        background: #2d2d2d; 
        color: #f8f8f2; 
        padding: 12px; 
        border-radius: 6px; 
        overflow-x: auto; 
        margin: 8px 0; 
      }
      .content pre code { 
        background: none; 
        color: inherit; 
        padding: 0; 
      }
      .divider { 
        border: none; 
        border-top: 1px solid #eee; 
        margin: 16px 0; 
      }
      @media print {
        body { padding: 20px; }
        .no-print { display: none; }
      }
    </style>
  `;

  let html = `<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <title>${escapeHtml(projectName)} - 问答记录</title>
  ${styles}
</head>
<body>
  <div class="header">
    <h1>${escapeHtml(projectName)} - 项目问答记录</h1>
    <div class="meta">导出时间：${new Date().toLocaleString('zh-CN')} | 共 ${messages.length} 条消息</div>
  </div>`;

  messages.forEach((msg, index) => {
    const timeStr = msg.timestamp
      ? new Date(msg.timestamp).toLocaleString('zh-CN')
      : '';
    const roleLabel = msg.role === 'user' ? '用户提问' : 'AI 助手回答';
    const emoji = msg.role === 'user' ? '❓' : '🤖';

    html += `
  <div class="message">
    <div class="message-header">
      <span class="role-badge ${msg.role}">${emoji} ${roleLabel}</span>
      ${timeStr ? `<span class="timestamp">${timeStr}</span>` : ''}
    </div>
    <div class="content ${msg.role}">${formatContentForHTML(msg.content)}</div>
  </div>`;

    if (index < messages.length - 1) {
      html += '\n  <hr class="divider">';
    }
  });

  html += `
  <script>
    window.onload = function() {
      setTimeout(function() { window.print(); }, 300);
    };
  </script>
</body>
</html>`;

  printWindow.document.write(html);
  printWindow.document.close();
}

/**
 * 将内容格式化为 HTML（支持基本 Markdown）
 */
function formatContentForHTML(content: string): string {
  let html = escapeHtml(content);

  // 代码块
  html = html.replace(/```(\w*)\n([\s\S]*?)```/g, (_, lang, code) => {
    return `<pre><code>${code}</code></pre>`;
  });

  // 行内代码
  html = html.replace(/`([^`]+)`/g, '<code>$1</code>');

  // 粗体
  html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');

  // 斜体
  html = html.replace(/\*(.+?)\*/g, '<em>$1</em>');

  // 换行
  html = html.replace(/\n/g, '<br>');

  return html;
}

function escapeHtml(text: string): string {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

function downloadBlob(blob: Blob, filename: string): void {
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}
