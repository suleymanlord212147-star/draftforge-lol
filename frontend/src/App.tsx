import React, { useEffect, useState } from 'react';
import {
  Award,
  Download,
  Flame,
  Layers,
  Lock,
  Play,
  RotateCcw,
  Shield,
  Sparkles,
  Swords,
  TrendingUp,
} from 'lucide-react';

export default function App() {
  const [meta, setMeta] = useState<{ teams: string[]; champions: string[]; events: string[] } | null>(null);
  const [health, setHealth] = useState<any>(null);
  const [team, setTeam] = useState('Cloud9 Kia');
  const [side, setSide] = useState('');
  const [scouting, setScouting] = useState<any>(null);
  const [tab, setTab] = useState<'scouting' | 'fearless' | 'selfscout'>('scouting');

  // Fearless Draft state
  const [blueTeam, setBlueTeam] = useState('Cloud9 Kia');
  const [redTeam, setRedTeam] = useState('FlyQuest');
  const [gameNum, setGameNum] = useState(1);
  const [lockedChamps, setLockedChamps] = useState<string[]>([]);
  const [blueBans, setBlueBans] = useState<string[]>([]);
  const [redBans, setRedBans] = useState<string[]>([]);
  const [bluePicks, setBluePicks] = useState<string[]>([]);
  const [redPicks, setRedPicks] = useState<string[]>([]);
  const [activeSlot, setActiveSlot] = useState<{ side: 'blue' | 'red'; kind: 'ban' | 'pick' }>({ side: 'blue', kind: 'pick' });
  const [champSearch, setChampSearch] = useState('');
  const [simResult, setSimResult] = useState<any>(null);
  const [c9Self, setC9Self] = useState<any>(null);

  useEffect(() => {
    fetch('/api/health').then((r) => r.json()).then(setHealth).catch(() => {});
    fetch('/api/meta')
      .then((r) => r.json())
      .then((m) => {
        setMeta(m);
        if (m.teams.includes('Cloud9 Kia')) setTeam('Cloud9 Kia');
      })
      .catch(() => {});
    fetch('/api/scouting?team=Cloud9%20Kia').then((r) => r.json()).then(setC9Self).catch(() => {});
  }, []);

  useEffect(() => {
    const p = new URLSearchParams();
    if (team) p.set('team', team);
    if (side) p.set('side', side);
    fetch(`/api/scouting?${p.toString()}`)
      .then((r) => r.json())
      .then(setScouting)
      .catch(() => {});
  }, [team, side]);

  useEffect(() => {
    fetch('/api/draft/simulate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        blue_team: blueTeam,
        red_team: redTeam,
        game_num: gameNum,
        locked_champions: lockedChamps,
        blue_bans: blueBans,
        red_bans: redBans,
        blue_picks: bluePicks,
        red_picks: redPicks,
      }),
    })
      .then((r) => r.json())
      .then(setSimResult)
      .catch(() => {});
  }, [blueTeam, redTeam, gameNum, lockedChamps, blueBans, redBans, bluePicks, redPicks]);

  const unavailable = new Set([...lockedChamps, ...blueBans, ...redBans, ...bluePicks, ...redPicks]);

  const assignChampion = (champ: string) => {
    if (unavailable.has(champ)) return;
    if (activeSlot.side === 'blue' && activeSlot.kind === 'ban' && blueBans.length < 5) {
      setBlueBans([...blueBans, champ]);
    } else if (activeSlot.side === 'red' && activeSlot.kind === 'ban' && redBans.length < 5) {
      setRedBans([...redBans, champ]);
    } else if (activeSlot.side === 'blue' && activeSlot.kind === 'pick' && bluePicks.length < 5) {
      setBluePicks([...bluePicks, champ]);
    } else if (activeSlot.side === 'red' && activeSlot.kind === 'pick' && redPicks.length < 5) {
      setRedPicks([...redPicks, champ]);
    }
  };

  const lockAndNextGame = () => {
    const nextLocked = Array.from(new Set([...lockedChamps, ...bluePicks, ...redPicks]));
    setLockedChamps(nextLocked);
    setBlueBans([]);
    setRedBans([]);
    setBluePicks([]);
    setRedPicks([]);
    setGameNum((g) => Math.min(5, g + 1));
  };

  const resetSeries = () => {
    setLockedChamps([]);
    setBlueBans([]);
    setRedBans([]);
    setBluePicks([]);
    setRedPicks([]);
    setGameNum(1);
  };

  const filteredChamps = (meta?.champions || []).filter((c) =>
    c.toLowerCase().includes(champSearch.toLowerCase())
  );

  return (
    <div className="min-h-screen bg-[#070b14] text-slate-100 flex flex-col">
      {/* Header */}
      <header className="border-b border-slate-800/80 bg-[#0b1120]/90 backdrop-blur sticky top-0 z-30">
        <div className="max-w-[1540px] mx-auto px-5 py-3 flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-sky-400 to-indigo-600 flex items-center justify-center shadow-lg shadow-sky-500/20">
              <Swords className="w-5 h-5 text-white" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-lg font-bold text-white">DraftForge LoL</h1>
                <span className="px-2 py-0.5 text-[11px] font-semibold rounded-full bg-sky-500/15 text-sky-300 border border-sky-500/30">
                  FEARLESS DRAFT & MACRO SCOUTING
                </span>
              </div>
              <p className="text-xs text-slate-400">
                GRID 2025–2026 LCS / LTA Coaching Studio — Automated Macro Insights & Bo5 Fearless Simulator
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            {health && (
              <div className="hidden md:flex items-center gap-3 text-xs text-slate-400 bg-slate-900/80 px-3 py-1.5 rounded-lg border border-slate-800">
                <span><strong className="text-sky-400">{health.series_count}</strong> Series</span>
                <span>•</span>
                <span><strong className="text-sky-400">{health.games_count}</strong> Games</span>
                <span>•</span>
                <span><strong className="text-sky-400">{health.champions_count}</strong> Champions</span>
              </div>
            )}
            <button
              onClick={() => window.open(`/api/dossier?team=${encodeURIComponent(team)}`, '_blank')}
              className="flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-sky-500 hover:bg-sky-400 text-slate-950 font-semibold text-xs cursor-pointer"
            >
              <Download className="w-3.5 h-3.5" />
              Export Draft Dossier
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-[1540px] w-full mx-auto px-5 py-5 flex-1 space-y-5">
        {/* Team & Side Bar */}
        <section className="bg-[#0d1424] border border-slate-800/90 rounded-2xl p-4 flex flex-wrap items-center justify-between gap-4">
          <div className="flex flex-wrap items-center gap-3">
            <label className="flex flex-col gap-1">
              <span className="text-[10px] font-semibold uppercase tracking-wider text-slate-400">Scout Team</span>
              <select
                value={team}
                onChange={(e) => setTeam(e.target.value)}
                className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-white"
              >
                {(meta?.teams || []).map((t) => (
                  <option key={t} value={t}>{t}</option>
                ))}
              </select>
            </label>
            <label className="flex flex-col gap-1">
              <span className="text-[10px] font-semibold uppercase tracking-wider text-slate-400">Side Filter</span>
              <select
                value={side}
                onChange={(e) => setSide(e.target.value)}
                className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-white"
              >
                <option value="">Both Sides (Blue + Red)</option>
                <option value="blue">Blue Side Only</option>
                <option value="red">Red Side Only</option>
              </select>
            </label>
          </div>

          <div className="flex flex-wrap gap-2">
            {[
              { id: 'scouting', label: 'Macro Scouting & How-To-Win', icon: Layers },
              { id: 'fearless', label: 'Fearless Draft Simulator (Bo5)', icon: Swords },
              { id: 'selfscout', label: 'Fearless Shift & Cloud9 Kia Audit', icon: Shield },
            ].map((t) => {
              const Icon = t.icon;
              const active = tab === t.id;
              return (
                <button
                  key={t.id}
                  onClick={() => setTab(t.id as any)}
                  className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-semibold transition cursor-pointer ${
                    active
                      ? 'bg-sky-500 text-slate-950 shadow-lg shadow-sky-500/20'
                      : 'bg-slate-900 text-slate-300 hover:bg-slate-800 border border-slate-800'
                  }`}
                >
                  <Icon className="w-3.5 h-3.5" />
                  {t.label}
                </button>
              );
            })}
          </div>
        </section>

        {/* KPI Strip */}
        {scouting && (
          <section className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <KpiCard
              icon={<Award className="w-4 h-4 text-sky-400" />}
              label="Winrate (Blue / Red)"
              value={`${scouting.winrate}%`}
              sub={`Blue: ${scouting.blue_winrate}% • Red: ${scouting.red_winrate}% (${scouting.games_count} games)`}
            />
            <KpiCard
              icon={<Flame className="w-4 h-4 text-amber-400" />}
              label="First Dragon vs Voidgrubs"
              value={`${scouting.macro.first_dragon_pct ?? 0}% / ${scouting.macro.first_grub_pct ?? 0}%`}
              sub={`First Herald: ${scouting.macro.first_herald_pct ?? 0}%`}
            />
            <KpiCard
              icon={<TrendingUp className="w-4 h-4 text-emerald-400" />}
              label="First Tower / Avg Game"
              value={`${scouting.macro.first_tower_pct ?? 0}%`}
              sub={`Avg duration: ${scouting.avg_duration_min} min • First Baron: ${scouting.macro.first_baron_pct ?? 0}%`}
            />
            <KpiCard
              icon={<Sparkles className="w-4 h-4 text-purple-400" />}
              label="Top Priority Pick"
              value={scouting.top_picks[0]?.champion || '—'}
              sub={
                scouting.top_picks[0]
                  ? `${scouting.top_picks[0].pick_pct}% pick • ${scouting.top_picks[0].winrate}% WR`
                  : 'No data'
              }
            />
          </section>
        )}

        {/* TAB 1: Macro Scouting & How-To-Win */}
        {tab === 'scouting' && scouting && (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
            <div className="lg:col-span-5 space-y-4">
              <div className="bg-[#0d1424] border border-slate-800/90 rounded-2xl p-4 space-y-3">
                <h2 className="text-sm font-bold text-white">Evidence-Backed "How to Win" Draft Insights</h2>
                {scouting.insights.map((ins: any, idx: number) => (
                  <div key={idx} className="p-3 rounded-xl bg-slate-900/80 border border-slate-800">
                    <span className="text-[11px] font-bold text-amber-400">{ins.priority}</span>
                    <p className="text-xs text-white font-medium mt-1 leading-relaxed">{ins.headline}</p>
                    <p className="text-[11px] text-slate-400 mt-1">{ins.evidence}</p>
                  </div>
                ))}
              </div>

              <div className="bg-[#0d1424] border border-slate-800/90 rounded-2xl p-4 space-y-2.5">
                <h3 className="text-xs font-bold uppercase tracking-wider text-slate-300">
                  Macro Objective Priority ({team})
                </h3>
                {[
                  { label: 'First Dragon', val: scouting.macro.first_dragon_pct || 0, col: '#38bdf8' },
                  { label: 'First Voidgrubs', val: scouting.macro.first_grub_pct || 0, col: '#a855f7' },
                  { label: 'First Rift Herald', val: scouting.macro.first_herald_pct || 0, col: '#22c55e' },
                  { label: 'First Tower', val: scouting.macro.first_tower_pct || 0, col: '#f59e0b' },
                  { label: 'First Baron', val: scouting.macro.first_baron_pct || 0, col: '#f43f5e' },
                ].map((m) => (
                  <div key={m.label}>
                    <div className="flex justify-between text-xs mb-1">
                      <span className="text-slate-200">{m.label}</span>
                      <span className="text-slate-400">{m.val}%</span>
                    </div>
                    <div className="h-2 bg-slate-800 rounded-full overflow-hidden">
                      <div className="h-full rounded-full" style={{ width: `${m.val}%`, backgroundColor: m.col }} />
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="lg:col-span-7 bg-[#0d1424] border border-slate-800/90 rounded-2xl p-4">
              <h2 className="text-sm font-bold text-white mb-3">
                Champion Pool & Fearless Frequency Matrix ({team})
              </h2>
              <div className="overflow-x-auto">
                <table className="w-full text-xs text-left">
                  <thead className="text-slate-400 border-b border-slate-800">
                    <tr>
                      <th className="py-2">Champion</th>
                      <th>Picks</th>
                      <th>Pick %</th>
                      <th>Winrate</th>
                      <th>Game 1</th>
                      <th>Game 2+ Fearless</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800/70">
                    {scouting.top_picks.map((p: any) => (
                      <tr key={p.champion} className="hover:bg-slate-900/60">
                        <td className="py-2 font-semibold text-white">{p.champion}</td>
                        <td>{p.picks}</td>
                        <td className="text-sky-300">{p.pick_pct}%</td>
                        <td className={p.winrate >= 50 ? 'text-emerald-400 font-semibold' : 'text-rose-400'}>
                          {p.winrate}%
                        </td>
                        <td>{p.g1_picks}</td>
                        <td>{p.g2_plus_picks}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}

        {/* TAB 2: Interactive Fearless Draft Simulator */}
        {tab === 'fearless' && (
          <section className="space-y-4">
            {/* Live Draft Winrate Impact Bar */}
            <div className="bg-[#0d1424] border border-slate-800/90 rounded-2xl p-4">
              <div className="flex flex-wrap items-center justify-between gap-3 mb-3">
                <div className="flex items-center gap-3">
                  <span className="px-2.5 py-1 rounded-lg bg-sky-500/20 text-sky-300 text-xs font-bold border border-sky-500/30">
                    GAME {gameNum} — FEARLESS DRAFT
                  </span>
                  <span className="text-xs text-slate-400 flex items-center gap-1">
                    <Lock className="w-3.5 h-3.5 text-amber-400" />
                    {lockedChamps.length} Champions Locked from Prior Games
                  </span>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    onClick={lockAndNextGame}
                    className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-amber-500 hover:bg-amber-400 text-slate-950 font-semibold text-xs cursor-pointer"
                  >
                    <Play className="w-3.5 h-3.5" />
                    Lock Picks & Advance to Game {Math.min(5, gameNum + 1)}
                  </button>
                  <button
                    onClick={resetSeries}
                    className="flex items-center gap-1 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs cursor-pointer"
                  >
                    <RotateCcw className="w-3 h-3" /> Reset Bo5
                  </button>
                </div>
              </div>

              {simResult && (
                <div>
                  <div className="flex justify-between text-xs font-bold mb-1">
                    <span className="text-sky-400">{blueTeam} (Blue): {simResult.blue_win_prob}%</span>
                    <span className="text-slate-400">Live Draft Winrate Impact</span>
                    <span className="text-rose-400">{redTeam} (Red): {simResult.red_win_prob}%</span>
                  </div>
                  <div className="h-3 bg-rose-500/40 rounded-full overflow-hidden flex">
                    <div
                      className="h-full bg-sky-500 transition-all duration-300"
                      style={{ width: `${simResult.blue_win_prob}%` }}
                    />
                  </div>
                </div>
              )}
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
              {/* Blue Side Board */}
              <div className="lg:col-span-3 bg-[#0d1424] border border-sky-500/30 rounded-2xl p-4 space-y-3">
                <select
                  value={blueTeam}
                  onChange={(e) => setBlueTeam(e.target.value)}
                  className="w-full bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs font-bold text-sky-300"
                >
                  {(meta?.teams || []).map((t) => <option key={t} value={t}>{t} (Blue)</option>)}
                </select>
                <SlotGroup
                  title="Blue Bans (5)"
                  items={blueBans}
                  max={5}
                  active={activeSlot.side === 'blue' && activeSlot.kind === 'ban'}
                  onSelect={() => setActiveSlot({ side: 'blue', kind: 'ban' })}
                  onRemove={(c) => setBlueBans(blueBans.filter((x) => x !== c))}
                />
                <SlotGroup
                  title="Blue Picks (5)"
                  items={bluePicks}
                  max={5}
                  active={activeSlot.side === 'blue' && activeSlot.kind === 'pick'}
                  onSelect={() => setActiveSlot({ side: 'blue', kind: 'pick' })}
                  onRemove={(c) => setBluePicks(bluePicks.filter((x) => x !== c))}
                />
              </div>

              {/* Center Champion Pool & Smart Recommendations */}
              <div className="lg:col-span-6 bg-[#0d1424] border border-slate-800/90 rounded-2xl p-4 space-y-3">
                <div className="flex items-center justify-between gap-2">
                  <input
                    type="text"
                    placeholder="Search champion to ban/pick..."
                    value={champSearch}
                    onChange={(e) => setChampSearch(e.target.value)}
                    className="flex-1 bg-slate-900 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-white"
                  />
                  <span className="text-[11px] text-sky-300 font-semibold">
                    Assigning: {activeSlot.side.toUpperCase()} {activeSlot.kind.toUpperCase()}
                  </span>
                </div>

                {simResult?.recommended_picks && (
                  <div className="p-2.5 rounded-xl bg-slate-900/80 border border-slate-800">
                    <div className="text-[10px] font-bold uppercase tracking-wider text-emerald-400 mb-1.5">
                      Top Remaining Fearless Recommendations (Click to Draft)
                    </div>
                    <div className="flex flex-wrap gap-1.5">
                      {simResult.recommended_picks.map((r: any) => (
                        <button
                          key={r.champion}
                          onClick={() => assignChampion(r.champion)}
                          className="px-2.5 py-1 rounded-lg bg-emerald-500/15 border border-emerald-500/30 text-emerald-300 text-xs hover:bg-emerald-500/25 cursor-pointer"
                        >
                          {r.champion} ({r.winrate}%)
                        </button>
                      ))}
                    </div>
                  </div>
                )}

                <div className="grid grid-cols-3 sm:grid-cols-4 gap-1.5 max-h-72 overflow-y-auto pr-1">
                  {filteredChamps.map((c) => {
                    const isLocked = lockedChamps.includes(c);
                    const isUsed = unavailable.has(c);
                    return (
                      <button
                        key={c}
                        disabled={isUsed}
                        onClick={() => assignChampion(c)}
                        className={`px-2 py-1.5 rounded-lg text-xs text-left truncate border transition ${
                          isLocked
                            ? 'bg-amber-950/30 border-amber-800/40 text-amber-500/60 line-through cursor-not-allowed'
                            : isUsed
                            ? 'bg-slate-900/40 border-slate-800 text-slate-600 cursor-not-allowed'
                            : 'bg-slate-900 border-slate-800 text-slate-200 hover:border-sky-400 cursor-pointer'
                        }`}
                      >
                        {c}
                      </button>
                    );
                  })}
                </div>
              </div>

              {/* Red Side Board */}
              <div className="lg:col-span-3 bg-[#0d1424] border border-rose-500/30 rounded-2xl p-4 space-y-3">
                <select
                  value={redTeam}
                  onChange={(e) => setRedTeam(e.target.value)}
                  className="w-full bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs font-bold text-rose-300"
                >
                  {(meta?.teams || []).map((t) => <option key={t} value={t}>{t} (Red)</option>)}
                </select>
                <SlotGroup
                  title="Red Bans (5)"
                  items={redBans}
                  max={5}
                  active={activeSlot.side === 'red' && activeSlot.kind === 'ban'}
                  onSelect={() => setActiveSlot({ side: 'red', kind: 'ban' })}
                  onRemove={(c) => setRedBans(redBans.filter((x) => x !== c))}
                />
                <SlotGroup
                  title="Red Picks (5)"
                  items={redPicks}
                  max={5}
                  active={activeSlot.side === 'red' && activeSlot.kind === 'pick'}
                  onSelect={() => setActiveSlot({ side: 'red', kind: 'pick' })}
                  onRemove={(c) => setRedPicks(redPicks.filter((x) => x !== c))}
                />
              </div>
            </div>
          </section>
        )}

        {/* TAB 3: Fearless Pool Shift & Cloud9 Kia Self-Scout */}
        {tab === 'selfscout' && scouting && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            <div className="bg-[#0d1424] border border-slate-800/90 rounded-2xl p-4 space-y-3">
              <h2 className="text-sm font-bold text-white">Fearless Draft Progression ({team})</h2>
              <div className="space-y-2.5">
                {scouting.fearless_shift.map((f: any) => (
                  <div key={f.stage} className="p-3 rounded-xl bg-slate-900/80 border border-slate-800 flex items-center justify-between">
                    <div>
                      <div className="text-xs font-bold text-white">{f.stage}</div>
                      <div className="text-[11px] text-slate-400">
                        {f.games} games • {f.unique_champs} unique champions played
                      </div>
                    </div>
                    <span className="text-lg font-bold text-sky-400">{f.winrate}% WR</span>
                  </div>
                ))}
              </div>
            </div>

            <div className="bg-[#0d1424] border border-slate-800/90 rounded-2xl p-4 space-y-3">
              <h2 className="text-sm font-bold text-white">Cloud9 Kia Self-Scouting & Respect Bans</h2>
              {c9Self && (
                <div className="space-y-2">
                  {c9Self.insights.map((ins: any, i: number) => (
                    <div key={i} className="p-3 rounded-xl bg-slate-900/80 border border-slate-800 text-xs">
                      <span className="font-bold text-sky-400">{ins.priority}</span>
                      <p className="text-white mt-1">{ins.headline}</p>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

function KpiCard({ icon, label, value, sub }: { icon: React.ReactNode; label: string; value: string; sub: string }) {
  return (
    <div className="bg-[#0d1424] border border-slate-800/90 rounded-2xl p-4">
      <div className="flex items-center justify-between text-xs text-slate-400 mb-1">
        <span>{label}</span>
        {icon}
      </div>
      <div className="text-2xl font-bold text-white">{value}</div>
      <div className="text-[11px] text-slate-400 mt-1 truncate">{sub}</div>
    </div>
  );
}

function SlotGroup({
  title,
  items,
  max,
  active,
  onSelect,
  onRemove,
}: {
  title: string;
  items: string[];
  max: number;
  active: boolean;
  onSelect: () => void;
  onRemove: (c: string) => void;
}) {
  return (
    <div
      onClick={onSelect}
      className={`p-2.5 rounded-xl border transition cursor-pointer ${
        active ? 'bg-slate-900 border-sky-400' : 'bg-slate-900/60 border-slate-800'
      }`}
    >
      <div className="text-[11px] font-semibold text-slate-400 mb-2">{title}</div>
      <div className="space-y-1">
        {Array.from({ length: max }).map((_, idx) => {
          const c = items[idx];
          return (
            <div
              key={idx}
              className="px-2.5 py-1.5 rounded-lg bg-slate-950/70 border border-slate-800 text-xs flex justify-between items-center"
            >
              <span className={c ? 'text-white font-medium' : 'text-slate-600'}>{c || 'Empty Slot'}</span>
              {c && (
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    onRemove(c);
                  }}
                  className="text-rose-400 hover:text-rose-300 text-[10px]"
                >
                  ✕
                </button>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
