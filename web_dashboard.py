# web_dashboard.py
import http.server
import socketserver
import json
import urllib.parse
import sys
import io
from orchestrator import SDoHBrokerOrchestrator
from data.clinical_cases import CLINICAL_CASES

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PORT = 8501
orchestrator = SDoHBrokerOrchestrator()

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SDoH Last-Mile Broker | Autonomous Multi-Agent Swarm</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
    <style>
        /* ─── CSS VARIABLE THEMES ────────────────────────── */
        :root {
            --bg-page:    #f9fafb;
            --bg-card:    #ffffff;
            --bg-inner:   #f3f4f6;
            --bg-input:   #ffffff;
            --border:     #e5e7eb;
            --text-main:  #1f2937;
            --text-muted: #6b7280;
            --text-mono:  #374151;
            --phone-frame:#d1d5db;
            --phone-bg:   #f9fafb;
            --phone-chat: #f3f4f6;
            --shadow:     rgba(0,0,0,0.10);
        }

        /* ─── DARK THEME ─────────────────────────────────── */
        body.theme-dark {
            --bg-page:    #0f172a;
            --bg-card:    #1e293b;
            --bg-inner:   #0f172a;
            --bg-input:   #0f172a;
            --border:     #334155;
            --text-main:  #f1f5f9;
            --text-muted: #94a3b8;
            --text-mono:  #cbd5e1;
            --phone-frame:#1f2937;
            --phone-bg:   #111827;
            --phone-chat: #1f2937;
            --shadow:     rgba(0,0,0,0.50);
        }

        /* ─── COLORBLIND / HIGH CONTRAST ─────────────────── */
        body.theme-cb {
            --bg-page:    #ffffff;
            --bg-card:    #ffffff;
            --bg-inner:   #fff9db;
            --bg-input:   #ffffff;
            --border:     #000000;
            --text-main:  #000000;
            --text-muted: #333333;
            --text-mono:  #000000;
            --phone-frame:#000000;
            --phone-bg:   #ffffff;
            --phone-chat: #fff9db;
            --shadow:     rgba(0,0,0,0.25);
        }
        body.theme-cb .text-blue-600,
        body.theme-cb .text-blue-400,
        body.theme-cb .text-blue-500 { color: #0057b8 !important; }
        body.theme-cb .text-emerald-400,
        body.theme-cb .text-emerald-600 { color: #006400 !important; }
        body.theme-cb .text-rose-400   { color: #8b0000 !important; }
        body.theme-cb .text-amber-300,
        body.theme-cb .text-amber-400  { color: #8b5e00 !important; }
        body.theme-cb .text-purple-400 { color: #4b0082 !important; }
        body.theme-cb .bg-blue-500,
        body.theme-cb .bg-blue-600     { background:#0057b8 !important; }
        body.theme-cb .bg-emerald-500  { background:#006400 !important; }
        body.theme-cb .border          { border-width:2px !important; }

        /* ─── APPLY CSS VARIABLES ────────────────────────── */
        body                      { background: var(--bg-page); color: var(--text-main); }
        section, header           { background: var(--bg-card) !important; border-color: var(--border) !important; }
        .card-inner               { background: var(--bg-inner) !important; border-color: var(--border) !important; }
        textarea, select, input   { background: var(--bg-input) !important; color: var(--text-main) !important; border-color: var(--border) !important; }
        .font-mono                { color: var(--text-mono); }
        .text-muted               { color: var(--text-muted) !important; }

        .phone-container {
            width: 320px;
            height: 590px;
            border-radius: 36px;
            border: 10px solid var(--phone-frame);
            box-shadow: 0 25px 50px -12px var(--shadow);
            background: var(--phone-bg);
            position: relative;
            overflow: hidden;
        }
        #chatBox { background: var(--phone-chat) !important; }

        /* ─── THEME SWITCHER BUTTONS ─────────────────────── */
        .theme-btn {
            padding: 5px 12px;
            border-radius: 9999px;
            font-size: 11px;
            font-weight: 600;
            cursor: pointer;
            border: 1.5px solid transparent;
            transition: all 0.2s;
        }
        .theme-btn.active   { border-color: #3b82f6; box-shadow: 0 0 0 2px rgba(59,130,246,0.3); }
        #btn-light  { background:#f3f4f6; color:#1f2937; }
        #btn-dark   { background:#1e293b; color:#f1f5f9; }
        #btn-cb     { background:#fff9db; color:#000; border:1.5px solid #000; letter-spacing:0.3px; }
    </style>
</head>
<body class="bg-gray-50 text-gray-800 font-sans min-h-screen p-4 md:p-6">
    <!-- Top Header -->
    <header class="max-w-7xl mx-auto mb-6 flex flex-col md:flex-row items-center justify-between gap-4 border-b border-gray-200 pb-4">
        <div>
            <div class="flex items-center gap-3">
                <span class="p-2.5 bg-blue-600/20 border border-blue-500/40 rounded-xl text-blue-400 text-xl">
                    <i class="fa-solid fa-handshake-angle"></i>
                </span>
                <div>
                    <h1 class="text-2xl md:text-3xl font-bold bg-gradient-to-r from-blue-600 via-emerald-600 to-indigo-600 bg-clip-text text-transparent">
                        The SDoH "Last-Mile" Broker
                    </h1>
                    <p class="text-xs md:text-sm text-gray-500">Autonomous Multi-Agent Swarm Bridging Clinical EHR Notes to Social Services</p>
                </div>
            </div>
        </div>
        <div class="flex items-center gap-3 flex-wrap">
            <!-- Team Badges -->
            <span class="px-3 py-1 bg-purple-100 border border-purple-300 text-purple-700 text-xs font-semibold rounded-full flex items-center gap-1.5">
                <i class="fa-solid fa-brain text-purple-500"></i> AIML
            </span>
            <span class="px-3 py-1 bg-amber-100 border border-amber-300 text-amber-700 text-xs font-semibold rounded-full flex items-center gap-1.5">
                <i class="fa-solid fa-bolt text-amber-500"></i> EEE
            </span>
            <span class="px-3 py-1 bg-emerald-100 border border-emerald-300 text-emerald-700 text-xs font-semibold rounded-full flex items-center gap-1.5">
                <i class="fa-solid fa-shield-halved text-emerald-600"></i> Cyber
            </span>
            <!-- Theme Switcher -->
            <div class="flex items-center gap-1.5 ml-2 border-l border-gray-200 pl-3">
                <span class="text-[10px] text-gray-400 font-medium mr-0.5">Theme:</span>
                <button id="btn-light" class="theme-btn active" onclick="setTheme('light')">☀️ Light</button>
                <button id="btn-dark"  class="theme-btn"        onclick="setTheme('dark')">🌙 Dark</button>
                <button id="btn-cb"    class="theme-btn"        onclick="setTheme('cb')" title="High Contrast mode for Color Blindness & Visual Impairments">👁 Accessible</button>
            </div>
        </div>
    </header>

    <!-- Main 3-Column Grid -->
    <main class="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-12 gap-6">
        
        <!-- Left Panel: Doctor EHR Note View (Cols 4) -->
        <section class="lg:col-span-4 bg-white border border-gray-200 rounded-2xl p-5 flex flex-col shadow-xl">
            <div class="flex items-center justify-between mb-4 border-b border-gray-200 pb-3">
                <div class="flex items-center gap-2 text-blue-400 font-semibold">
                    <i class="fa-solid fa-stethoscope"></i>
                    <span>Clinical EHR Ingestion</span>
                </div>
                <span class="text-xs px-2 py-0.5 bg-blue-500/20 text-blue-300 rounded border border-blue-500/30">HL7 FHIR Document</span>
            </div>

            <!-- Case Selector -->
            <label class="text-xs text-gray-500 mb-1 font-medium">Select Simulated Patient Case:</label>
            <select id="caseSelector" onchange="loadCase()" class="w-full bg-white border border-gray-300 text-gray-800 text-sm rounded-lg p-2.5 mb-3 focus:ring-2 focus:ring-blue-500 focus:outline-none">
                <option value="0">Case 1: Maria Rodriguez (Diabetes & Transit Barrier)</option>
                <option value="1">Case 2: James Wilson (Heart Failure & Food Insecurity)</option>
                <option value="2">Case 3: David Chen (Asthma & Mold/Housing Hazard)</option>
            </select>

            <!-- Language Selector -->
            <div class="grid grid-cols-2 gap-2 mb-3">
                <div>
                    <label class="text-[11px] text-gray-500 mb-1 block font-medium">Patient Native Language:</label>
                    <select id="langSelector" class="w-full bg-white border border-gray-300 text-gray-800 text-xs rounded-lg p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none">
                        <option value="Tamil">Tamil (தமிழ்)</option>
                        <option value="Malayalam">Malayalam (മലയാളം)</option>
                        <option value="Urdu">Urdu (اردو)</option>
                        <option value="Kannada">Kannada (ಕನ್ನಡ)</option>
                        <option value="Hindi">Hindi (हिन्दी)</option>
                        <option value="Telugu">Telugu (తెలుగు)</option>
                        <option value="Spanish">Spanish (Español)</option>
                        <option value="English">English</option>
                        <option value="Mandarin">Mandarin (中文)</option>
                        <option value="Vietnamese">Vietnamese (Tiếng Việt)</option>
                        <option value="Arabic">Arabic (العربية)</option>
                        <option value="French">French (Français)</option>
                    </select>
                </div>
                <div>
                    <label class="text-[11px] text-gray-500 mb-1 block font-medium">Patient Diagnosis:</label>
                    <div id="patientDiagnosis" class="text-xs text-emerald-400 font-semibold p-2 bg-white rounded-lg border border-gray-200 truncate">
                        Type 2 Diabetes
                    </div>
                </div>
            </div>

            <!-- Raw Doctor Progress Note -->
            <label class="text-xs text-gray-500 mb-1 font-medium">Unstructured Doctor Progress Note:</label>
            <textarea id="rawNote" rows="11" class="w-full bg-white/80 border border-gray-200 text-gray-600 font-mono text-xs rounded-lg p-3 mb-2 focus:ring-2 focus:ring-blue-500 focus:outline-none resize-none leading-relaxed"></textarea>

            <!-- Name Warning Banner (hidden by default) -->
            <div id="nameWarningBanner" class="hidden mb-3 px-3 py-2.5 bg-yellow-900/40 border border-yellow-500/50 text-yellow-300 text-xs rounded-lg flex items-start gap-2">
                <i class="fa-solid fa-triangle-exclamation text-yellow-400 mt-0.5 shrink-0"></i>
                <span id="nameWarningText">Patient name not found. Please add: <b>Name Arjun Mehta</b> in your note.</span>
            </div>

            <button onclick="runPipeline()" id="runBtn" class="w-full py-3 bg-gradient-to-r from-blue-600 to-emerald-600 hover:from-blue-500 hover:to-emerald-500 text-white font-semibold rounded-xl transition duration-200 flex items-center justify-center gap-2 shadow-lg shadow-blue-900/30">
                <i class="fa-solid fa-play"></i>
                <span>Deploy Autonomous SDoH Swarm</span>
            </button>

            <!-- EHR Closed Loop Indicator -->
            <div class="mt-4 p-3 bg-white/60 border border-gray-200/80 rounded-xl flex items-center justify-between">
                <div class="flex items-center gap-2">
                    <i class="fa-solid fa-file-medical text-gray-500"></i>
                    <span class="text-xs text-gray-600">FHIR ServiceRequest:</span>
                </div>
                <span id="ehrStatusBadge" class="text-xs font-bold px-2.5 py-1 bg-amber-500/20 text-amber-300 border border-amber-500/40 rounded-full">
                    AWAITING_ANALYSIS
                </span>
            </div>
        </section>

        <!-- Center Panel: Swarm Subsystem Live Output (Cols 5) -->
        <section class="lg:col-span-5 bg-white border border-gray-200 rounded-2xl p-5 flex flex-col shadow-xl">
            <div class="flex items-center justify-between mb-4 border-b border-gray-200 pb-3">
                <div class="flex items-center gap-2 text-purple-400 font-semibold">
                    <i class="fa-solid fa-network-wired"></i>
                    <span>Swarm Multi-Domain Intelligence</span>
                </div>
                <span id="execTimeBadge" class="text-xs text-gray-500">Execution: 0.00s</span>
            </div>

            <!-- Tab Headers for 3 Domains -->
            <div class="flex gap-2 mb-4 border-b border-gray-200 pb-2">
                <button onclick="switchTab('cyber')" id="tabBtnCyber" class="px-3 py-1.5 text-xs font-semibold rounded-lg bg-emerald-950 border border-emerald-500/40 text-emerald-300">
                    <i class="fa-solid fa-shield-halved mr-1"></i> Cyber (HIPAA & Merkle)
                </button>
                <button onclick="switchTab('aiml')" id="tabBtnAiml" class="px-3 py-1.5 text-xs font-semibold rounded-lg bg-gray-100 text-gray-500 hover:text-gray-700">
                    <i class="fa-solid fa-brain mr-1"></i> AIML (Z-Codes & Broker)
                </button>
                <button onclick="switchTab('eee')" id="tabBtnEee" class="px-3 py-1.5 text-xs font-semibold rounded-lg bg-gray-100 text-gray-500 hover:text-gray-700">
                    <i class="fa-solid fa-bolt mr-1"></i> EEE (Transit & Queue)
                </button>
            </div>

            <!-- Tab 1: Cybersecurity -->
            <div id="tabCyber" class="flex-1 flex flex-col space-y-3">
                <div class="p-3 bg-white/70 border border-gray-200 rounded-xl">
                    <div class="flex justify-between items-center mb-1">
                        <span class="text-xs font-bold text-emerald-400"><i class="fa-solid fa-user-shield mr-1"></i> HIPAA Safe Harbor De-Identification</span>
                        <span id="piiCleanBadge" class="text-[10px] bg-emerald-500/20 text-emerald-300 px-2 py-0.5 rounded border border-emerald-500/40">100% PII Scrubbed</span>
                    </div>
                    <p class="text-[11px] text-gray-500">Scrubbed Direct Identifiers: <span id="redactionsCount" class="text-emerald-300 font-mono">0 entities</span></p>
                    <div id="sanitizedSnippet" class="mt-2 p-2 bg-white border border-gray-200 rounded text-[11px] font-mono text-gray-600 max-h-24 overflow-y-auto">
                        Waiting for ingestion...
                    </div>
                </div>

                <div class="p-3 bg-white/70 border border-gray-200 rounded-xl flex-1 flex flex-col">
                    <div class="flex justify-between items-center mb-2">
                        <span class="text-xs font-bold text-emerald-400"><i class="fa-solid fa-link mr-1"></i> Cryptographic Merkle Audit Trail</span>
                        <button onclick="tamperDemo()" class="text-[10px] px-2 py-0.5 bg-rose-500/20 hover:bg-rose-500/30 text-rose-300 border border-rose-500/40 rounded transition">
                            <i class="fa-solid fa-triangle-exclamation mr-1"></i> Test Tamper Defense
                        </button>
                    </div>
                    <div class="text-[10px] text-gray-500 mb-1">Merkle Root: <span id="merkleRootText" class="text-emerald-400 font-mono truncate">Pending...</span></div>
                    <div id="auditLogList" class="space-y-1.5 overflow-y-auto max-h-48 text-[11px] font-mono text-gray-500">
                        <div class="p-1.5 bg-white rounded border border-gray-200">Genesis Block Initialized</div>
                    </div>
                </div>
            </div>

            <!-- Tab 2: AIML -->
            <div id="tabAiml" class="hidden flex-1 flex flex-col space-y-3">
                <div class="p-3 bg-white/70 border border-gray-200 rounded-xl">
                    <div class="flex justify-between items-center mb-2">
                        <span class="text-xs font-bold text-purple-400"><i class="fa-solid fa-magnifying-glass-chart mr-1"></i> SDoH Detective Z-Code Extraction</span>
                        <span id="zCodeBadge" class="text-xs font-bold px-2 py-0.5 bg-purple-500/20 text-purple-300 border border-purple-500/40 rounded">Z59.82</span>
                    </div>
                    <p class="text-xs text-gray-600 mb-1">Category: <span id="sdohCategory" class="text-purple-300 font-medium">Transportation</span></p>
                    <p class="text-[11px] text-gray-500 italic">" <span id="sdohQuote">Evidence quote will appear here</span> "</p>
                </div>

                <div class="p-3 bg-white/70 border border-gray-200 rounded-xl flex-1">
                    <span class="text-xs font-bold text-purple-400 mb-2 block"><i class="fa-solid fa-file-signature mr-1"></i> Automated Intake Form Payload (JSON)</span>
                    <pre id="formPayloadPre" class="p-2 bg-gray-50 border border-gray-200 rounded text-[10px] font-mono text-indigo-300 max-h-48 overflow-y-auto">Waiting for broker matching...</pre>
                </div>
            </div>

            <!-- Tab 3: EEE -->
            <div id="tabEee" class="hidden flex-1 flex flex-col space-y-3">
                <div class="p-3 bg-white/70 border border-gray-200 rounded-xl">
                    <div class="flex justify-between items-center mb-2">
                        <div class="flex justify-between items-center mb-1">
                        <span class="text-xs font-bold text-amber-400"><i class="fa-solid fa-satellite-dish mr-1"></i> Live GPS Routing & Isochrone</span>
                        <span id="tdiBadge" class="text-xs font-bold px-2 py-0.5 bg-amber-500/20 text-amber-300 border border-amber-500/40 rounded">TDI: 8.4/10</span>
                    </div>
                    <div class="text-[10px] text-gray-600 font-mono mb-1 p-1 bg-gray-50 rounded border border-gray-200 flex justify-between">
                        <span id="gpsRouteText" class="text-amber-300">Route: Origin ➔ Destination</span>
                        <span id="gpsDistanceText" class="text-gray-500">0.0 km</span>
                    </div>
                    </div>
                    <div class="grid grid-cols-3 gap-2 my-2 text-center text-xs">
                        <div class="p-2 bg-white rounded border border-gray-200">
                            <div class="text-[10px] text-gray-500">Walking</div>
                            <div id="walkTimeVal" class="text-rose-400 font-bold">95 mins</div>
                        </div>
                        <div class="p-2 bg-white rounded border border-gray-200">
                            <div class="text-[10px] text-gray-500">Public Bus</div>
                            <div id="busTimeVal" class="text-amber-400 font-bold">62 mins</div>
                        </div>
                        <div class="p-2 bg-white rounded border border-gray-200">
                            <div class="text-[10px] text-gray-500">Rideshare Voucher</div>
                            <div id="rideshareTimeVal" class="text-emerald-400 font-bold">14 mins</div>
                        </div>
                    </div>
                    <p class="text-[11px] text-emerald-400 font-medium">Time Saved: <span id="timeSavedVal">48 mins</span> with guaranteed arrival</p>
                </div>

                <div class="p-3 bg-white/70 border border-gray-200 rounded-xl">
                    <span class="text-xs font-bold text-amber-400 mb-2 block"><i class="fa-solid fa-scale-balanced mr-1"></i> Resource Optimization & Budget Allocation</span>
                    <div class="text-[11px] text-gray-600 space-y-1">
                        <div class="flex justify-between">
                            <span>Daily NGO Subsidy Pool:</span>
                            <span class="font-mono text-amber-300">$1,000.00</span>
                        </div>
                        <div class="flex justify-between">
                            <span>Allocated to Candidate:</span>
                            <span id="allocatedCost" class="font-mono text-emerald-400">$32.50 (Priority 8.7/10)</span>
                        </div>
                        <div class="flex justify-between">
                            <span>Remaining NGO Capacity:</span>
                            <span id="remainingBudget" class="font-mono text-gray-600">$967.50</span>
                        </div>
                    </div>
                </div>
            </div>
        </section>

        <!-- Right Panel: Interactive Patient Mobile Simulator (Cols 3) -->
        <section class="lg:col-span-3 flex flex-col items-center justify-center">
            <div class="phone-container p-4 flex flex-col justify-between">
                <!-- Phone Speaker & Notch -->
                <div class="w-full flex justify-between items-center text-[10px] text-gray-500 px-2 pt-1 border-b border-gray-200/80 pb-2">
                    <span id="phoneTime">9:41 AM</span>
                    <div class="w-12 h-3 bg-gray-100 rounded-full"></div>
                    <div class="flex items-center gap-1">
                        <i class="fa-solid fa-signal text-[9px]"></i>
                        <i class="fa-solid fa-wifi text-[9px]"></i>
                        <i class="fa-solid fa-battery-full text-[9px]"></i>
                    </div>
                </div>

                <!-- Chat Header -->
                <div class="py-2 text-center border-b border-gray-200">
                    <div class="w-10 h-10 mx-auto rounded-full bg-blue-600/30 border border-blue-500/50 flex items-center justify-center text-blue-300 text-sm mb-1">
                        <i class="fa-solid fa-hospital-user"></i>
                    </div>
                    <div class="text-xs font-bold text-gray-700">Clinic Care Team</div>
                    <div id="patientPhoneLang" class="text-[10px] text-emerald-400 flex items-center justify-center gap-1">
                        <span class="w-1.5 h-1.5 rounded-full bg-emerald-500"></span> Verified Secure SMS (Tamil)
                    </div>
                </div>

                <!-- Chat Messages Scroll Area -->
                <div id="chatBox" class="flex-1 py-3 overflow-y-auto space-y-2 text-xs">
                    <div class="bg-gray-100 text-gray-600 p-2.5 rounded-2xl rounded-tl-none max-w-[90%] leading-relaxed text-[11px]">
                        Awaiting incoming health support dispatch...
                    </div>
                </div>

                <!-- Reply Actions -->
                <div id="replyArea" class="pt-2 border-t border-gray-200 space-y-2">
                    <div class="grid grid-cols-2 gap-1.5">
                        <button onclick="patientReply('1')" id="reply1Btn" class="py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded-lg text-xs font-bold transition">
                            Reply "1" (Confirm)
                        </button>
                        <button onclick="patientReply('2')" id="reply2Btn" class="py-2 bg-slate-700 hover:bg-slate-600 text-gray-700 rounded-lg text-xs font-medium transition">
                            Reply "2" (Change)
                        </button>
                    </div>
                    <div class="text-[9px] text-center text-gray-400">Automated Patient Liaison Agent (Closed-Loop)</div>
                </div>
            </div>
        </section>

    </main>

    <script>
        let currentResults = null;
        const cases = """ + json.dumps(CLINICAL_CASES) + """;

        function loadCase() {
            const idx = document.getElementById('caseSelector').value;
            const c = cases[idx];
            document.getElementById('rawNote').value = c.unstructured_note.trim();
            document.getElementById('langSelector').value = c.preferred_language;
            document.getElementById('patientDiagnosis').innerText = c.clinical_diagnosis.split('(')[0];
            document.getElementById('ehrStatusBadge').innerText = 'AWAITING_ANALYSIS';
            document.getElementById('ehrStatusBadge').className = 'text-xs font-bold px-2.5 py-1 bg-amber-500/20 text-amber-300 border border-amber-500/40 rounded-full';
            document.getElementById('patientPhoneLang').innerHTML = `<span class="w-1.5 h-1.5 rounded-full bg-emerald-500"></span> Verified Secure SMS (${c.preferred_language})`;
        }

        function switchTab(tab) {
            document.getElementById('tabCyber').classList.add('hidden');
            document.getElementById('tabAiml').classList.add('hidden');
            document.getElementById('tabEee').classList.add('hidden');
            
            document.getElementById('tabBtnCyber').className = 'px-3 py-1.5 text-xs font-semibold rounded-lg bg-gray-100 text-gray-500 hover:text-gray-700';
            document.getElementById('tabBtnAiml').className = 'px-3 py-1.5 text-xs font-semibold rounded-lg bg-gray-100 text-gray-500 hover:text-gray-700';
            document.getElementById('tabBtnEee').className = 'px-3 py-1.5 text-xs font-semibold rounded-lg bg-gray-100 text-gray-500 hover:text-gray-700';

            if (tab === 'cyber') {
                document.getElementById('tabCyber').classList.remove('hidden');
                document.getElementById('tabBtnCyber').className = 'px-3 py-1.5 text-xs font-semibold rounded-lg bg-emerald-950 border border-emerald-500/40 text-emerald-300';
            } else if (tab === 'aiml') {
                document.getElementById('tabAiml').classList.remove('hidden');
                document.getElementById('tabBtnAiml').className = 'px-3 py-1.5 text-xs font-semibold rounded-lg bg-purple-950 border border-purple-500/40 text-purple-300';
            } else if (tab === 'eee') {
                document.getElementById('tabEee').classList.remove('hidden');
                document.getElementById('tabBtnEee').className = 'px-3 py-1.5 text-xs font-semibold rounded-lg bg-amber-950 border border-amber-500/40 text-amber-300';
            }
        }

        async function runPipeline() {
            const idx = document.getElementById('caseSelector').value;
            const noteText = document.getElementById('rawNote').value;
            const selectedLang = document.getElementById('langSelector').value;
            const runBtn = document.getElementById('runBtn');
            runBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> <span>Processing Swarm Pipeline...</span>';

            try {
                const response = await fetch('/api/run', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        case_index: parseInt(idx), 
                        custom_note: noteText,
                        preferred_language: selectedLang
                    })
                });
                const data = await response.json();
                currentResults = data;
                renderResults(data);

                // Show inline name warning if name was not detected
                const warningEl = document.getElementById('nameWarningBanner');
                const warningText = document.getElementById('nameWarningText');
                if (data.name_warning) {
                    warningText.innerHTML = data.name_warning;
                    warningEl.classList.remove('hidden');
                } else {
                    warningEl.classList.add('hidden');
                }
            } catch (e) {
                console.error(e);
            } finally {
                runBtn.innerHTML = '<i class="fa-solid fa-play"></i> <span>Deploy Autonomous SDoH Swarm</span>';
            }
        }

        function renderResults(data) {
            document.getElementById('execTimeBadge').innerText = `Execution: ${data.execution_time_sec}s`;
            
            // Cyber tab
            const cyber = data.stage_1_cyber;
            document.getElementById('redactionsCount').innerText = `${cyber.pii_report.redactions_count} identifiers`;
            document.getElementById('sanitizedSnippet').innerText = cyber.deidentified_note;
            document.getElementById('merkleRootText').innerText = data.integrity_report.merkle_root.substring(0, 20) + '...';

            // Merkle audit list
            const auditList = document.getElementById('auditLogList');
            auditList.innerHTML = '';
            const stages = ['stage_1_cyber', 'stage_2_aiml', 'stage_3_eee_transit', 'stage_4_aiml_broker', 'stage_5_eee_optimizer', 'stage_6_sms_liaison'];
            stages.forEach(st => {
                if (data[st] && data[st].audit_block) {
                    const blk = data[st].audit_block;
                    const item = document.createElement('div');
                    item.className = 'p-1.5 bg-white rounded border border-gray-200 text-[10px] flex justify-between';
                    item.innerHTML = `<span class="text-emerald-300 font-bold">${blk.stage}</span><span class="text-gray-400 font-mono">${blk.block_hash.substring(0, 10)}...</span>`;
                    auditList.appendChild(item);
                }
            });

            // AIML tab
            const aiml = data.stage_2_aiml.sdoh_analysis;
            document.getElementById('zCodeBadge').innerText = aiml.icd10_z_code;
            document.getElementById('sdohCategory').innerText = aiml.category;
            document.getElementById('sdohQuote').innerText = aiml.extracted_evidence;
            document.getElementById('formPayloadPre').innerText = JSON.stringify(data.stage_4_aiml_broker.form_payload, null, 2);

            // EEE tab
            const eee = data.stage_3_eee_transit.transit_report;
            document.getElementById('tdiBadge').innerText = `TDI: ${eee.transit_desert_index_score}/10`;
            if (document.getElementById('gpsRouteText')) {
                document.getElementById('gpsRouteText').innerText = `📍 ${eee.origin_name} ➔ ${eee.destination_name}`;
                document.getElementById('gpsDistanceText').innerText = `${eee.distance_km} km (${eee.distance_to_clinic_miles} mi)`;
            }
            document.getElementById('walkTimeVal').innerText = `${eee.modalities.walking.est_time_mins} mins`;
            document.getElementById('busTimeVal').innerText = `${eee.modalities.public_bus.est_time_mins} mins`;
            document.getElementById('rideshareTimeVal').innerText = `${eee.modalities.medical_rideshare.est_time_mins} mins`;
            document.getElementById('timeSavedVal').innerText = `${eee.time_saved_mins_via_rideshare} mins`;

            // SMS Chat
            const sms = data.stage_6_sms_liaison.sms_package;
            const chatBox = document.getElementById('chatBox');
            document.getElementById('patientPhoneLang').innerHTML = `<span class="w-1.5 h-1.5 rounded-full bg-emerald-500"></span> Verified Secure SMS (${sms.language})`;
            chatBox.innerHTML = `
                <div class="bg-blue-500 text-white p-2.5 rounded-2xl rounded-tl-none max-w-[90%] leading-relaxed text-[11px] shadow">
                    ${sms.sms_body}
                </div>
            `;

            document.getElementById('ehrStatusBadge').innerText = 'INTERVENTION_DISPATCHED';
            document.getElementById('ehrStatusBadge').className = 'text-xs font-bold px-2.5 py-1 bg-blue-500/20 text-blue-300 border border-blue-500/40 rounded-full';
        }

        async function patientReply(choice) {
            const chatBox = document.getElementById('chatBox');
            const selectedLang = document.getElementById('langSelector').value;
            const userMsg = choice === '1' ? '1 (Confirm)' : '2 (Need other time)';
            
            chatBox.innerHTML += `
                <div class="bg-slate-700 text-gray-800 p-2 rounded-2xl rounded-tr-none ml-auto max-w-[75%] text-[11px] text-right">
                    ${userMsg}
                </div>
            `;

            const resp = await fetch('/api/reply', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({reply_text: choice, language: selectedLang})
            });
            const data = await resp.json();

            chatBox.innerHTML += `
                <div class="bg-emerald-500 text-white p-2.5 rounded-2xl rounded-tl-none max-w-[90%] leading-relaxed text-[11px] mt-2 shadow">
                    ${data.confirmation_message}
                </div>
            `;
            chatBox.scrollTop = chatBox.scrollHeight;

            if (data.action === 'CLOSED_LOOP_SUCCESS') {
                document.getElementById('ehrStatusBadge').innerText = 'CLOSED_LOOP_COMPLETED';
                document.getElementById('ehrStatusBadge').className = 'text-xs font-bold px-2.5 py-1 bg-emerald-500/20 text-emerald-300 border border-emerald-500/40 rounded-full';
            }
        }

        async function tamperDemo() {
            const resp = await fetch('/api/tamper', {method: 'POST'});
            const data = await resp.json();
            alert(`Cybersecurity Tamper Test Result:\\nValid: ${data.is_valid}\\nDetection: ${data.error}`);
        }


        function setTheme(mode) {
            document.body.classList.remove('theme-dark', 'theme-cb');
            if (mode === 'dark') document.body.classList.add('theme-dark');
            if (mode === 'cb')   document.body.classList.add('theme-cb');
            localStorage.setItem('sdoh_theme', mode);
            // Update active button highlight
            ['light','dark','cb'].forEach(m => {
                const btn = document.getElementById('btn-' + m);
                if (btn) btn.classList.toggle('active', m === mode);
            });
        }

        // Restore saved theme on load
        (function(){
            const saved = localStorage.getItem('sdoh_theme') || 'light';
            setTheme(saved);
        })();

        window.onload = loadCase;
    </script>
</body>
</html>
"""

class SDoHRequestHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path.startswith("/index") or self.path.endswith(".html"):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_PAGE.encode("utf-8"))
        else:
            super().do_GET()

    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)

        if self.path == "/api/run":
            req_json = json.loads(post_data.decode("utf-8"))
            case_idx = req_json.get("case_index", 0)
            custom_note = req_json.get("custom_note")
            custom_lang = req_json.get("preferred_language")

            case = dict(CLINICAL_CASES[case_idx])
            if custom_note:
                case["unstructured_note"] = custom_note
            if custom_lang:
                case["preferred_language"] = custom_lang

            # Check if name can be detected before running
            raw_note = case.get("unstructured_note", "")
            detected_name = orchestrator.detective.extract_patient_name(raw_note)
            name_warning = None
            if custom_note and not detected_name:
                name_warning = "⚠️ Patient name not found in your note. Please add a line like: Name Arjun Mehta — otherwise the system cannot personalize the SMS."

            result = orchestrator.process_case(case)
            if name_warning:
                result["name_warning"] = name_warning
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(result).encode("utf-8"))

        elif self.path == "/api/reply":
            req_json = json.loads(post_data.decode("utf-8"))
            reply_text = req_json.get("reply_text", "1")
            lang = req_json.get("language", "English")
            reply_result = orchestrator.liaison.process_patient_reply(reply_text, language=lang)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(reply_result).encode("utf-8"))

        elif self.path == "/api/tamper":
            orchestrator.ledger.tamper_with_block(1, "fake_field", "CORRUPTED_PAYLOAD")
            verify_result = orchestrator.ledger.verify_integrity()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(verify_result).encode("utf-8"))

if __name__ == "__main__":
    server = socketserver.TCPServer(("", PORT), SDoHRequestHandler)
    print(f"SDoH Last-Mile Broker Web Dashboard Live on http://localhost:{PORT}")
    server.serve_forever()
