/**
 * Typed API client for anti-chaotic-ai FastAPI backend.
 * Import and use in any component.
 */

const BASE = "http://localhost:8000/api";

// ── Types ─────────────────────────────────────────────────────────────────────

export interface Paper {
    arxiv_id: string;
    title: string;
    authors: string[];
    abstract: string;
    published: string;
    url: string;
    pdf_url: string;
    categories: string[];
}

export interface NoteItem {
    filename: string;
    slug: string;
    title: string;
    arxiv_id: string;
    arxiv_url: string;
    published: string;
    summarized: string;
    authors: string;
    categories: string;
    tags: string[];
    todo_count: number;
    complete: boolean;
}

export interface SkillItem {
    name: string;
    description: string;
    version: string;
    author: string;
    trigger: string;
    todo_count: number;
    valid: boolean;
    has_scripts: boolean;
    has_references: boolean;
    has_assets: boolean;
}

export interface ValidationResult {
    skill: string;
    passed: boolean;
    errors: string[];
    warnings: string[];
}

export interface IndexResult {
    path: string;
    total: number;
    complete: number;
    in_progress: number;
    tags: Record<string, number>;
    preview: string;
    dry_run: boolean;
}

// SSE event payloads
export type SSEEvent =
    | { type: "progress"; step: string; message: string; index?: number; total?: number }
    | { type: "paper"; data: Paper }
    | { type: "done"; slug?: string; path?: string; already_existed?: boolean; total_filled?: number }
    | { type: "filled"; filename: string; filled_count: number; remaining: number; dry_run: boolean }
    | { type: "skip"; filename: string; message: string }
    | { type: "warning"; message: string; filename?: string }
    | { type: "error"; message: string; filename?: string }
    | { type: "index_done"; message: string };


// ── Papers ────────────────────────────────────────────────────────────────────

export const papers = {
    fetch: (q: string): Promise<Paper> =>
        fetch(`${BASE}/papers/fetch?q=${encodeURIComponent(q)}`).then(r => {
            if (!r.ok) return r.json().then(e => Promise.reject(e.detail));
            return r.json();
        }),

    summarize: (arxiv_id: string, overwrite = false): Promise<{ slug: string; path: string; already_existed: boolean }> =>
        fetch(`${BASE}/papers/summarize`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ arxiv_id, overwrite }),
        }).then(r => r.json()),

    /**
     * Fetch + summarize with SSE progress stream.
     * onEvent is called for every SSE event received.
     */
    fetchStream(q: string, onEvent: (e: SSEEvent) => void): () => void {
        const es = new EventSource(`${BASE}/papers/fetch/stream?q=${encodeURIComponent(q)}`);
        for (const evt of ["progress", "paper", "done", "error"] as const) {
            es.addEventListener(evt, (e: MessageEvent) => {
                const data = JSON.parse(e.data);
                onEvent({ type: evt as any, ...data });
            });
        }
        es.addEventListener("done", () => es.close());
        es.addEventListener("error", () => es.close());
        return () => es.close();
    },
};


// ── Notes ─────────────────────────────────────────────────────────────────────

export const notes = {
    list: (sort: "date" | "title" | "status" = "date"): Promise<NoteItem[]> =>
        fetch(`${BASE}/notes/?sort=${sort}`).then(r => r.json()),

    get: (filename: string): Promise<{ filename: string; content: string }> =>
        fetch(`${BASE}/notes/${filename}`).then(r => r.json()),

    delete: (filename: string): Promise<void> =>
        fetch(`${BASE}/notes/${filename}`, { method: "DELETE" }).then(() => { }),

    /**
     * Auto-fill TODOs in selected notes with SSE progress stream.
     */
    autofillStream(
        filenames: string[],
        model: string,
        dry_run: boolean,
        onEvent: (e: SSEEvent) => void,
    ): () => void {
        let closed = false;
        fetch(`${BASE}/notes/autofill/stream`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ filenames, model, dry_run }),
        }).then(async res => {
            const reader = res.body!.getReader();
            const decoder = new TextDecoder();
            let buf = "";

            while (!closed) {
                const { done, value } = await reader.read();
                if (done) break;
                buf += decoder.decode(value, { stream: true });

                const parts = buf.split("\n\n");
                buf = parts.pop() ?? "";

                for (const part of parts) {
                    const eventLine = part.match(/^event: (.+)$/m);
                    const dataLine = part.match(/^data: (.+)$/m);
                    if (eventLine && dataLine) {
                        try {
                            const data = JSON.parse(dataLine[1]);
                            onEvent({ type: eventLine[1] as any, ...data });
                        } catch { }
                    }
                }
            }
        });
        return () => { closed = true; };
    },
};


// ── Skills ────────────────────────────────────────────────────────────────────

export const skills = {
    list: (): Promise<SkillItem[]> =>
        fetch(`${BASE}/skills/`).then(r => r.json()),

    get: (name: string): Promise<SkillItem> =>
        fetch(`${BASE}/skills/${name}`).then(r => r.json()),

    getContent: (name: string): Promise<{ name: string; content: string }> =>
        fetch(`${BASE}/skills/${name}/content`).then(r => r.json()),

    create: (name: string): Promise<SkillItem> =>
        fetch(`${BASE}/skills/`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ name }),
        }).then(r => {
            if (!r.ok) return r.json().then(e => Promise.reject(e.detail));
            return r.json();
        }),

    delete: (name: string): Promise<void> =>
        fetch(`${BASE}/skills/${name}`, { method: "DELETE" }).then(() => { }),

    validateAll: (): Promise<ValidationResult[]> =>
        fetch(`${BASE}/skills/validate/all`).then(r => r.json()),

    validate: (name: string): Promise<ValidationResult> =>
        fetch(`${BASE}/skills/validate/${name}`).then(r => r.json()),
};


// ── Index ─────────────────────────────────────────────────────────────────────

export const index = {
    generate: (
        sort: "date" | "title" | "category" = "date",
        dry_run = false,
    ): Promise<IndexResult> =>
        fetch(`${BASE}/index/generate?sort=${sort}&dry_run=${dry_run}`, {
            method: "POST",
        }).then(r => r.json()),

    getReadme: (): Promise<{ content: string; exists: boolean }> =>
        fetch(`${BASE}/index/readme`).then(r => r.json()),
};