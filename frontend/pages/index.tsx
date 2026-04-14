import { ChangeEvent, useMemo, useState } from "react";
import Head from "next/head";
import Papa from "papaparse";
import Image from "next/image";

import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";
import { MetricsCard } from "@/components/ui/MetricsCard";
import { Badge } from "@/components/ui/Badge";
import { Toggle } from "@/components/ui/Toggle";
import { LogTerminal } from "@/components/ui/LogTerminal";
import { Sidebar } from "@/components/layout/Sidebar";
import { Header } from "@/components/layout/Header";
import { FormFillResult, LeadRecord, ScreenshotFrame } from "@/types/agent";

type Tab = "results" | "visual-qa";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE ?? "http://localhost:8001";

/* ─── SVG Icon helpers ──────────────────────────────────────────── */
const IconUsers = () => (
  <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.8}>
    <path strokeLinecap="round" strokeLinejoin="round" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z" />
  </svg>
);
const IconCheck = () => (
  <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.8}>
    <path strokeLinecap="round" strokeLinejoin="round" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
  </svg>
);
const IconAlert = () => (
  <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.8}>
    <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4.5c-.77-.833-2.694-.833-3.464 0L3.34 16.5c-.77.833.192 2.5 1.732 2.5z" />
  </svg>
);
const IconCpu = () => (
  <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.8}>
    <path strokeLinecap="round" strokeLinejoin="round" d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z" />
  </svg>
);
const IconPlay = () => (
  <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
    <path strokeLinecap="round" strokeLinejoin="round" d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z" />
    <path strokeLinecap="round" strokeLinejoin="round" d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
  </svg>
);
const IconUpload = () => (
  <svg className="h-8 w-8 text-txt-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
    <path strokeLinecap="round" strokeLinejoin="round" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
  </svg>
);
const IconLink = () => (
  <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
    <path strokeLinecap="round" strokeLinejoin="round" d="M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101m-.758-4.899a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.1 1.1" />
  </svg>
);
const IconSearch = () => (
  <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
    <path strokeLinecap="round" strokeLinejoin="round" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
  </svg>
);
const IconKey = () => (
  <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
    <path strokeLinecap="round" strokeLinejoin="round" d="M15 7a2 2 0 012 2m4 0a6 6 0 01-7.743 5.743L11 17H9v2H7v2H4a1 1 0 01-1-1v-2.586a1 1 0 01.293-.707l5.964-5.964A6 6 0 1121 9z" />
  </svg>
);
const IconImage = () => (
  <svg className="h-16 w-16 text-txt-3/30" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1}>
    <path strokeLinecap="round" strokeLinejoin="round" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
  </svg>
);
const IconInbox = () => (
  <svg className="h-16 w-16 text-txt-3/30" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1}>
    <path strokeLinecap="round" strokeLinejoin="round" d="M20 13V6a2 2 0 00-2-2H6a2 2 0 00-2 2v7m16 0v5a2 2 0 01-2 2H6a2 2 0 01-2-2v-5m16 0h-2.586a1 1 0 00-.707.293l-2.414 2.414a1 1 0 01-.707.293h-3.172a1 1 0 01-.707-.293l-2.414-2.414A1 1 0 006.586 13H4" />
  </svg>
);

export default function Home() {
  /* ─── State ──────────────────────────────────────────── */
  const [url, setUrl] = useState("http://localhost:8002/debug_form.html");
  const [apiKey, setApiKey] = useState("");
  const [headless, setHeadless] = useState(true);
  const [delay, setDelay] = useState(0.8);
  const [leadFileName, setLeadFileName] = useState<string>("No file selected");
  const [leads, setLeads] = useState<LeadRecord[]>([]);
  const [logs, setLogs] = useState<string[]>([]);
  const [results, setResults] = useState<FormFillResult[]>([]);
  const [frames, setFrames] = useState<ScreenshotFrame[]>([]);
  const [query, setQuery] = useState("");
  const [activeTab, setActiveTab] = useState<Tab>("results");
  const [isRunning, setIsRunning] = useState(false);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [logsExpanded, setLogsExpanded] = useState(true);

  /* ─── Derived ────────────────────────────────────────── */
  const successfulFills = useMemo(() => results.filter((r) => r.success).length, [results]);
  const errorRate = useMemo(() => {
    if (!results.length) return "0%";
    const failed = results.length - successfulFills;
    return `${Math.round((failed / results.length) * 100)}%`;
  }, [results, successfulFills]);
  const progressPercent = useMemo(() => {
    if (!leads.length) return 0;
    return Math.min(100, Math.round((results.length / leads.length) * 100));
  }, [leads.length, results.length]);

  const filteredResults = useMemo(() => {
    if (!query.trim()) return results;
    const q = query.toLowerCase();
    return results.filter((row) => JSON.stringify(row).toLowerCase().includes(q));
  }, [query, results]);

  /* ─── Helpers ────────────────────────────────────────── */
  const appendLog = (message: string) => {
    setLogs((prev) => [...prev, `[${new Date().toLocaleTimeString()}] ${message}`]);
  };

  const handleUpload = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;
    setLeadFileName(file.name);

    const extension = file.name.split(".").pop()?.toLowerCase();
    if (extension === "json") {
      file.text().then((content) => {
        const parsed = JSON.parse(content) as LeadRecord[] | LeadRecord;
        setLeads(Array.isArray(parsed) ? parsed : [parsed]);
        appendLog(`Loaded ${Array.isArray(parsed) ? parsed.length : 1} leads from JSON.`);
      });
      return;
    }

    Papa.parse<LeadRecord>(file, {
      header: true,
      skipEmptyLines: true,
      complete: (parsed) => {
        setLeads(parsed.data);
        appendLog(`Loaded ${parsed.data.length} leads from CSV.`);
      },
    });
  };

  /* ─── SSE Runner ────────────────────────────────────── */
  const runForLead = async (leadData: LeadRecord, leadIndex: number): Promise<void> => {
    let response: Response;
    try {
      response = await fetch(`${API_BASE}/run-agent`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          url,
          lead_data: leadData,
          api_key: apiKey,
          headless,
          request_delay: delay,
        }),
      });
    } catch {
      appendLog(`Lead ${leadIndex + 1}: failed to connect to API at ${API_BASE}. Is the backend running?`);
      return;
    }

    if (!response.ok || !response.body) {
      appendLog(`Lead ${leadIndex + 1}: request failed (${response.status}).`);
      return;
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const blocks = buffer.split("\n\n");
      buffer = blocks.pop() ?? "";
      for (const block of blocks) {
        const event = parseSseBlock(block);
        if (!event) continue;
        if (event.type === "status") {
          appendLog(`Lead ${leadIndex + 1}: ${event.payload.message}`);
        } else if (event.type === "screenshot") {
          setFrames((prev) => [...prev, event.payload as ScreenshotFrame]);
        } else if (event.type === "result") {
          setResults((prev) => [...prev, { ...(event.payload as FormFillResult), lead_index: leadIndex }]);
        } else if (event.type === "error") {
          appendLog(`Lead ${leadIndex + 1} error: ${event.payload.message}`);
        }
      }
    }
  };

  const handleStart = async () => {
    if (!url.trim() || !leads.length || !apiKey.trim()) {
      appendLog("Please set URL, upload leads, and provide API key.");
      return;
    }

    setIsRunning(true);
    setLogs([]);
    setResults([]);
    setFrames([]);
    for (let i = 0; i < leads.length; i += 1) {
      appendLog(`Starting lead ${i + 1}/${leads.length}...`);
      await runForLead(leads[i], i);
    }
    setIsRunning(false);
    appendLog("Batch execution complete.");
  };

  /* ─── Render ─────────────────────────────────────────── */
  return (
    <>
      <Head>
        <title>LeadFormAgent — Command Center</title>
        <meta name="description" content="AI-powered lead form automation command center with real-time execution monitoring" />
      </Head>

      <div className="flex min-h-screen bg-base">
        {/* ──── Sidebar ──── */}
        <Sidebar
          collapsed={sidebarCollapsed}
          onToggle={() => setSidebarCollapsed((p) => !p)}
        >
          {/* Upload */}
          <div>
            <p className="mb-3 text-[11px] font-semibold uppercase tracking-[0.2em] text-txt-3">
              Data Source
            </p>
            <label className="drop-zone flex cursor-pointer flex-col items-center gap-3 px-5 py-8 text-center">
              <IconUpload />
              <div>
                <p className="text-sm text-txt-2">Drop file or click to browse</p>
                <p className="mt-1 text-xs text-azure">{leadFileName}</p>
              </div>
              <input
                id="file-upload"
                className="hidden"
                type="file"
                accept=".csv,.json"
                onChange={handleUpload}
              />
            </label>
          </div>

          {/* Agent Settings */}
          <div>
            <p className="mb-3 text-[11px] font-semibold uppercase tracking-[0.2em] text-txt-3">
              Agent Config
            </p>
            <div className="space-y-4 rounded-xl border border-border-s bg-surface-1/50 p-4">
              <Toggle
                id="headless-toggle"
                checked={headless}
                onChange={setHeadless}
                label="Headless Mode"
              />

              <div>
                <div className="flex items-center justify-between">
                  <span className="text-sm text-txt-2">Execution Delay</span>
                  <span className="rounded-md bg-surface-3 px-2 py-0.5 font-mono text-xs text-azure">
                    {delay.toFixed(1)}s
                  </span>
                </div>
                <input
                  id="delay-slider"
                  type="range"
                  min={0.3}
                  max={1}
                  step={0.1}
                  value={delay}
                  onChange={(e) => setDelay(Number(e.target.value))}
                  className="mt-2 w-full accent-azure h-1 bg-surface-3 rounded-full appearance-none cursor-pointer
                    [&::-webkit-slider-thumb]:appearance-none [&::-webkit-slider-thumb]:h-4 [&::-webkit-slider-thumb]:w-4
                    [&::-webkit-slider-thumb]:rounded-full [&::-webkit-slider-thumb]:bg-azure [&::-webkit-slider-thumb]:shadow-glow-azure
                    [&::-webkit-slider-thumb]:cursor-pointer"
                />
              </div>
            </div>
          </div>

          {/* API Key */}
          <div>
            <p className="mb-3 text-[11px] font-semibold uppercase tracking-[0.2em] text-txt-3">
              Authentication
            </p>
            <div className="rounded-xl border border-border-s bg-surface-1/50 p-4">
              <Input
                id="api-key-input"
                type="password"
                value={apiKey}
                onChange={(e) => setApiKey(e.target.value)}
                placeholder="OpenAI API Key"
                icon={<IconKey />}
              />
            </div>
          </div>
        </Sidebar>

        {/* ──── Main ──── */}
        <div
          className="flex-1 flex flex-col transition-all duration-300"
          style={{ marginLeft: sidebarCollapsed ? "0px" : "300px" }}
        >
          <Header
            isRunning={isRunning}
            progressPercent={progressPercent}
            leadsLoaded={leads.length}
            sidebarCollapsed={sidebarCollapsed}
            onToggleSidebar={() => setSidebarCollapsed((p) => !p)}
          />

          <main className="flex-1 px-6 py-6 space-y-6 max-w-[1400px] mx-auto w-full">
            {/* URL Bar + Start */}
            <Card glow>
              <div className="flex flex-col gap-4 sm:flex-row">
                <Input
                  id="url-input"
                  value={url}
                  onChange={(e) => setUrl(e.target.value)}
                  placeholder="Target website URL"
                  icon={<IconLink />}
                />
                <Button
                  id="start-button"
                  onClick={handleStart}
                  disabled={isRunning || leads.length === 0}
                  loading={isRunning}
                  icon={!isRunning ? <IconPlay /> : undefined}
                  className="min-w-[180px] shrink-0"
                >
                  {isRunning ? "Processing…" : "Start Agent"}
                </Button>
              </div>
            </Card>

            {/* Metrics */}
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4 stagger-children">
              <MetricsCard
                label="Total Leads"
                value={leads.length}
                icon={<IconUsers />}
                accent="azure"
              />
              <MetricsCard
                label="Successful Fills"
                value={successfulFills}
                icon={<IconCheck />}
                accent="emerald"
              />
              <MetricsCard
                label="Error Rate"
                value={errorRate}
                icon={<IconAlert />}
                accent="rose"
              />
              <MetricsCard
                label="Model"
                value="GPT-4o Mini"
                icon={<IconCpu />}
                accent="amber"
                hint="AI field mapper"
              />
            </div>

            {/* Logs Terminal */}
            <LogTerminal
              logs={logs}
              expanded={logsExpanded}
              onToggle={() => setLogsExpanded((p) => !p)}
            />

            {/* Tabs */}
            <Card animate={false}>
              {/* Tab bar */}
              <div className="flex items-center gap-1 border-b border-border-s pb-0">
                {(["results", "visual-qa"] as Tab[]).map((tab) => (
                  <button
                    key={tab}
                    id={`tab-${tab}`}
                    onClick={() => setActiveTab(tab)}
                    className={[
                      "relative px-5 py-3 text-sm font-medium transition-colors",
                      activeTab === tab
                        ? "text-txt tab-active"
                        : "text-txt-3 hover:text-txt-2",
                    ].join(" ")}
                  >
                    {tab === "results" ? "Results" : "Visual QA"}
                  </button>
                ))}
              </div>

              {/* Tab content */}
              {activeTab === "results" ? (
                <div className="mt-5">
                  <Input
                    id="results-search"
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    placeholder="Search results…"
                    icon={<IconSearch />}
                  />

                  {filteredResults.length === 0 ? (
                    <div className="empty-state mt-6">
                      <IconInbox />
                      <p className="mt-3 text-sm text-txt-3">No results yet</p>
                      <p className="mt-1 text-xs text-txt-3/60">
                        Run the agent to see form fill results here
                      </p>
                    </div>
                  ) : (
                    <div className="mt-5 grid grid-cols-1 gap-4 xl:grid-cols-2 stagger-children">
                      {filteredResults.map((row, idx) => {
                        const latestPath = row.screenshot_paths.at(-1);
                        const fileName = latestPath?.split("/").pop();
                        const thumbnailUrl = fileName
                          ? `${API_BASE}/screenshots/${fileName}`
                          : null;
                        return (
                          <article
                            key={`${row.lead_index}-${idx}`}
                            className="result-card overflow-hidden"
                          >
                            {/* Thumbnail */}
                            {thumbnailUrl && (
                              <div className="overflow-hidden border-b border-border-s">
                                <Image
                                  src={thumbnailUrl}
                                  alt={fileName ?? "result screenshot"}
                                  width={1200}
                                  height={680}
                                  unoptimized
                                  className="h-40 w-full object-cover transition-transform duration-500 hover:scale-105"
                                />
                              </div>
                            )}

                            {/* Body */}
                            <div className="p-5">
                              <div className="flex items-start justify-between">
                                <div>
                                  <p className="text-[11px] uppercase tracking-[0.2em] text-txt-3">
                                    Lead #{(row.lead_index ?? 0) + 1}
                                  </p>
                                  <p className="mt-1 text-base font-semibold tracking-tight text-txt">
                                    {row.success ? "Completed" : "Needs Review"}
                                  </p>
                                </div>
                                <Badge
                                  variant={row.success ? "success" : "error"}
                                  pulse={!row.success}
                                >
                                  {row.success ? "Success" : "Error"}
                                </Badge>
                              </div>

                              {/* Fields info */}
                              <div className="mt-4 flex gap-4 text-xs text-txt-3">
                                <span>
                                  <span className="text-emerald font-mono">{row.fields_filled.length}</span>{" "}
                                  filled
                                </span>
                                {row.skipped_fields.length > 0 && (
                                  <span>
                                    <span className="text-amber font-mono">{row.skipped_fields.length}</span>{" "}
                                    skipped
                                  </span>
                                )}
                                {row.model_response_time_ms != null && (
                                  <span>
                                    <span className="text-azure font-mono">{row.model_response_time_ms}</span>ms
                                    AI
                                  </span>
                                )}
                              </div>

                              <p className="mt-3 text-sm text-txt-3 leading-relaxed">
                                {row.message ?? "No message returned."}
                              </p>
                            </div>
                          </article>
                        );
                      })}
                    </div>
                  )}
                </div>
              ) : (
                <div className="mt-5">
                  {frames.length === 0 ? (
                    <div className="empty-state">
                      <IconImage />
                      <p className="mt-3 text-sm text-txt-3">No screenshots captured</p>
                      <p className="mt-1 text-xs text-txt-3/60">
                        Screenshots will appear here as the agent executes
                      </p>
                    </div>
                  ) : (
                    <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3 stagger-children">
                      {frames.map((frame, idx) => (
                        <article
                          key={`${frame.file_name}-${idx}`}
                          className="group overflow-hidden rounded-xl border border-border-s bg-surface-1 transition-all duration-300 hover:border-border-m hover:shadow-depth-md"
                        >
                          <div className="overflow-hidden">
                            <Image
                              src={frame.url}
                              alt={frame.file_name}
                              width={1200}
                              height={680}
                              unoptimized
                              className="h-48 w-full object-cover transition-transform duration-500 group-hover:scale-105"
                            />
                          </div>
                          <div className="flex items-center justify-between border-t border-border-s px-4 py-3">
                            <p className="truncate font-mono text-xs text-txt-3">
                              {frame.file_name}
                            </p>
                            <Badge variant="info">Captured</Badge>
                          </div>
                        </article>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </Card>
          </main>
        </div>
      </div>
    </>
  );
}

/* ─── SSE Parser ────────────────────────────────────────────────── */
type ParsedSseEvent = { type: string; payload: Record<string, unknown> };

function parseSseBlock(block: string): ParsedSseEvent | null {
  const lines = block.split("\n");
  const eventType = lines
    .find((line) => line.startsWith("event:"))
    ?.replace("event:", "")
    .trim();
  const dataLine = lines
    .find((line) => line.startsWith("data:"))
    ?.replace("data:", "")
    .trim();
  if (!eventType || !dataLine) return null;
  try {
    return { type: eventType, payload: JSON.parse(dataLine) as Record<string, unknown> };
  } catch {
    return null;
  }
}
