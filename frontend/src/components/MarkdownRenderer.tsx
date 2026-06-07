'use client';

import React, { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { vscDarkPlus } from 'react-syntax-highlighter/dist/esm/styles/prism';
import { CopyIcon, CheckIcon, ChevronDownIcon } from './Icons';

interface MarkdownRendererProps {
  content: string;
  isStreaming?: boolean;
}

interface ParsedSection {
  type: 'thinking' | 'answer';
  content: string;
}

function parseStructuredContent(content: string): ParsedSection[] {
  const sections: ParsedSection[] = [];

  const thinkingMatch = content.match(/===THINKING_START===([\s\S]*?)===THINKING_END===/);
  const answerMatch = content.match(/===ANSWER_START===([\s\S]*?)===ANSWER_END===/);

  if (thinkingMatch) {
    sections.push({ type: 'thinking', content: thinkingMatch[1].trim() });
  }

  if (answerMatch) {
    sections.push({ type: 'answer', content: answerMatch[1].trim() });
  }

  if (sections.length === 0) {
    const thinkingStarted = content.includes('===THINKING_START===');
    const thinkingEnded = content.includes('===THINKING_END===');
    const answerStarted = content.includes('===ANSWER_START===');
    const answerEnded = content.includes('===ANSWER_END===');

    if (thinkingStarted && !thinkingEnded) {
      const thinkingContent = content.split('===THINKING_START===')[1] || '';
      sections.push({ type: 'thinking', content: thinkingContent.trim() });
    }

    if (answerStarted && !answerEnded) {
      const answerContent = content.split('===ANSWER_START===')[1] || '';
      sections.push({ type: 'answer', content: answerContent.trim() });
    }

    if (sections.length === 0) {
      sections.push({ type: 'answer', content: content.trim() });
    }
  } else {
    if (thinkingMatch && !answerMatch) {
      const afterThinking = content.split('===THINKING_END===')[1];
      if (afterThinking && afterThinking.trim()) {
        const remaining = afterThinking.trim();
        if (remaining !== '') {
          sections.push({ type: 'answer', content: remaining });
        }
      }
    }
  }

  return sections;
}

function preprocessMarkdown(content: string): string {
  if (/```[a-z]*\n[\s\S]*```/i.test(content)) return content;

  const result: string[] = [];
  const lines = content.split('\n');
  let i = 0;

  while (i < lines.length) {
    const line = lines[i];

    if (line.startsWith('##') || line.startsWith('# ')) {
      result.push(line);
      i++;
      continue;
    }

    // Only match "gdscript text" when it appears as a standalone marker at the start of a line
    // This avoids matching Chinese text like "是GDScript文本"
    const trimmedLine = line.trim();
    if (trimmedLine.toLowerCase() === 'gdscript text') {
      const codeLines: string[] = [];
      i++;

      while (i < lines.length) {
        const currentLine = lines[i];
        const currentTrimmed = currentLine.trim();

        if (currentLine.startsWith('##') || currentTrimmed === '' || currentTrimmed.toLowerCase() === 'gdscript text') {
          break;
        }

        codeLines.push(currentLine);
        i++;
      }

      if (codeLines.length > 0) {
        result.push('');
        result.push('```gdscript');
        result.push(codeLines.join('\n'));
        result.push('```');
        result.push('');
      }
    } else {
      result.push(line);
      i++;
    }
  }

  return result.join('\n');
}

function ThinkingSection({ content }: { content: string }) {
  const [expanded, setExpanded] = useState(true);

  return (
    <div className="mb-3 rounded-xl border border-purple-500/30 bg-purple-500/5 overflow-hidden">
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full flex items-center gap-2 px-4 py-2.5 hover:bg-purple-500/10 transition-colors text-left"
      >
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-4 h-4 text-purple-400 flex-shrink-0">
          <path d="M12 5a3 3 0 1 0-5.997.125 4 4 0 0 0-2.526 5.77 4 4 0 0 0 .556 6.588A4 4 0 1 0 12 18Z"/>
          <path d="M12 5a3 3 0 1 1 5.997.125 4 4 0 0 1 2.526 5.77 4 4 0 0 1-.556 6.588A4 4 0 1 1 12 18Z"/>
          <path d="M15 13a4.5 4.5 0 0 1-3-4 4.5 4.5 0 0 1-3 4"/>
        </svg>
        <span className="text-sm font-medium text-purple-300">思考过程</span>
        <ChevronDownIcon className={`w-4 h-4 text-gray-400 ml-auto transition-transform ${expanded ? 'rotate-180' : ''}`} />
      </button>

      {expanded && (
        <div className="px-4 pb-3 pt-1 border-t border-purple-500/20">
          <div className="markdown-content thinking-content text-sm text-gray-300">
            <ReactMarkdown
              remarkPlugins={[remarkGfm]}
              components={{
                code({ node, inline, className, children, ...props }: any) {
                  const match = /language-(\w+)/.exec(className || '');
                  const language = match ? match[1] : '';
                  const codeString = String(children).replace(/\n$/, '');

                  if (!inline && language) {
                    return <CodeBlock code={codeString} language={language} />;
                  }

                  return (
                    <code className="bg-purple-500/10 text-purple-200 px-1.5 py-0.5 rounded text-xs" {...props}>
                      {children}
                    </code>
                  );
                },
              }}
            >
              {preprocessMarkdown(content)}
            </ReactMarkdown>
          </div>
        </div>
      )}
    </div>
  );
}

export default function MarkdownRenderer({ content }: MarkdownRendererProps) {
  const sections = parseStructuredContent(content);

  if (sections.length === 0) {
    return null;
  }

  return (
    <div>
      {sections.map((section, index) => (
        <div key={index}>
          {section.type === 'thinking' ? (
            <ThinkingSection content={section.content} />
          ) : (
            <ReactMarkdown
              remarkPlugins={[remarkGfm]}
              className="markdown-content"
              components={{
                code({ node, inline, className, children, ...props }: any) {
                  const match = /language-(\w+)/.exec(className || '');
                  const language = match ? match[1] : '';
                  const codeString = String(children).replace(/\n$/, '');

                  if (!inline && language) {
                    return <CodeBlock code={codeString} language={language} />;
                  }

                  return (
                    <code className={className} {...props}>
                      {children}
                    </code>
                  );
                },
              }}
            >
              {preprocessMarkdown(section.content)}
            </ReactMarkdown>
          )}
        </div>
      ))}
    </div>
  );
}

function CodeBlock({ code, language }: { code: string; language: string }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(code);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (err) {
      console.error('复制失败:', err);
    }
  };

  const languageDisplay: Record<string, string> = {
    gdscript: 'GDScript',
    gdshader: 'GDShader',
    python: 'Python',
    javascript: 'JavaScript',
    typescript: 'TypeScript',
    json: 'JSON',
    yaml: 'YAML',
    bash: 'Bash',
    csharp: 'C#',
    glsl: 'GLSL',
  };

  return (
    <div className="code-block relative group my-3 rounded-lg overflow-hidden">
      <div className="flex items-center justify-between bg-godot-darker px-4 py-2 border-b border-gray-700">
        <span className="text-xs text-gray-400 font-medium">
          {languageDisplay[language] || language}
        </span>
        <button
          onClick={handleCopy}
          className="flex items-center gap-1.5 text-xs text-gray-400 hover:text-white transition-colors px-2 py-1 rounded hover:bg-godot-gray"
        >
          {copied ? (
            <>
              <CheckIcon className="w-3.5 h-3.5 text-green-400" />
              <span className="text-green-400">已复制</span>
            </>
          ) : (
            <>
              <CopyIcon className="w-3.5 h-3.5" />
              <span>复制代码</span>
            </>
          )}
        </button>
      </div>
      <div className="overflow-x-auto bg-[#1e1e1e]">
        <SyntaxHighlighter
          language={language === 'gdscript' ? 'python' : language}
          style={vscDarkPlus}
          wrapLines={true}
          wrapLongLines={true}
          customStyle={{
            margin: 0,
            padding: '16px',
            fontSize: '14px',
            lineHeight: '1.6',
            whiteSpace: 'pre-wrap',
            wordBreak: 'break-word',
          }}
          showLineNumbers={code.split('\n').length > 5}
          lineNumberStyle={{ color: '#4a5160', minWidth: '2.5em' }}
        >
          {code}
        </SyntaxHighlighter>
      </div>
    </div>
  );
}
