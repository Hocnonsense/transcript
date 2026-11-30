import type { Annotation } from './review/annotation';
import type { ReviewStore } from './review/reviewstore';
import type { Changes } from './review/text/diff';

interface MarkdownParser {
  enable(name: string): MarkdownParser;
  use(plugin: Window['texmath'], options: object): MarkdownParser;
  render(source: string): string;
}

declare global {
  interface Window {
    transcriptLoadRendererScripts(name: string): Promise<boolean>;
    mermaid: {
      initialize(options: { startOnLoad: boolean }): void;
      render(id: string, code: string, host: HTMLElement): Promise<{ svg: string }>;
    };
    hljs?: {
      highlight(code: string, options: { language: string }): { value: string };
    };
    Diff?: {
      diffChars: Changes;
      diffWordsWithSpace: Changes;
    };
    katex: { renderToString(source: string, options: object): string };
    texmath: (parser: MarkdownParser, options: object) => void;
    markdownit?: (preset: string, options: { html: boolean }) => MarkdownParser;
    transcriptInitNavigate?: () => void;
    transcriptReviewStore?: ReviewStore;
  }

  interface HTMLButtonElement {
    tmdAnnotation?: Annotation;
    tmdHideTimer?: number;
  }
}
