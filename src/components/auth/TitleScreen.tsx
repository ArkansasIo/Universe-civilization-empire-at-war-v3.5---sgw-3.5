import React, { useState } from 'react';
import {
  Shield,
  Sparkles,
  Swords,
  Globe,
  User,
  Lock,
  ArrowRight,
  CheckCircle2,
  Cpu,
  Crown,
  Building2,
  Compass,
  Mail,
  Sliders,
  Zap,
  Info,
  ChevronRight,
  ShieldAlert,
  BarChart3,
  Rocket,
  Award,
  Key,
  Terminal,
  Link,
  Users,
} from 'lucide-react';
import { sound } from '../../sound';
import { PlayerProfile, RaceId, AdminAuthSession, AdminCredentialAccount } from '../../types';
import { RACES, GOVERNMENTS } from '../../gameData';
import { DevelopmentCreditsView } from '../views/DevelopmentCreditsView';
import { PatchNotesModal } from '../modals/PatchNotesModal';
import { RootAdminUrlLoginModal } from '../modals/RootAdminUrlLoginModal';
import { getUiArt } from '../../utils/gameImages';
import './titleScreen.css';

const TITLE_REALMS = [
  { name: 'Aetherion Prime', region: 'US-East', ping: 12, value: 'Aetherion Prime (US-East) - 12ms' },
  { name: 'Beta-Centauri', region: 'EU-Central', ping: 45, value: 'Beta-Centauri (EU-Central) - 45ms' },
  { name: 'Gamma-Orionis', region: 'Asia-Pacific', ping: 110, value: 'Gamma-Orionis (Asia-Pacific) - 110ms' },
];

interface TitleScreenProps {
  profile: PlayerProfile;
  onLogin: (username: string, race: string) => void;
  onRegister: (
    username: string,
    race: string,
    gov: string,
    details?: {
      empireName?: string;
      capitalName?: string;
      leaderTitle?: string;
      originSector?: string;
      email?: string;
    }
  ) => void;
  onQuickStart: () => void;
  onRootAdminLogin?: (session: AdminAuthSession, account: AdminCredentialAccount) => void;
}

export const TitleScreen: React.FC<TitleScreenProps> = ({
  profile,
  onLogin,
  onRegister,
  onQuickStart,
  onRootAdminLogin,
}) => {
  const [authMode, setAuthMode] = useState<'splash' | 'login' | 'register' | 'servers'>('splash');
  const [regStep, setRegStep] = useState<1 | 2 | 3 | 4>(1);
  const [showCreditsModal, setShowCreditsModal] = useState<boolean>(false);
  const [showPatchModal, setShowPatchModal] = useState<boolean>(false);
  const [showRootAdminModal, setShowRootAdminModal] = useState<boolean>(false);
  const [patchModalTab, setPatchModalTab] = useState<'update' | 'patch'>('patch');

  // Login Form States
  const [usernameInput, setUsernameInput] = useState<string>(profile.username || 'Commander_Stephen');
  const [passwordInput, setPasswordInput] = useState<string>('••••••••••••');
  const [selectedServer, setSelectedServer] = useState<string>('Aetherion Prime (US-East) - 12ms');

  // Detailed Registration Form States
  const [regUsername, setRegUsername] = useState<string>('Commander_Stephen');
  const [regEmail, setRegEmail] = useState<string>('commander@aetherion.example');
  const [regPassword, setRegPassword] = useState<string>('PassCode9982!');
  const [regEmpireName, setRegEmpireName] = useState<string>('Terran Imperial Dominion');
  const [regCapitalName, setRegCapitalName] = useState<string>('Homeworld Earth');
  const [regLeaderTitle, setRegLeaderTitle] = useState<string>('High Commander');
  const [regOriginSector, setRegOriginSector] = useState<string>('Sector 1: Aetherion Reach (01:104:04)');
  const [selectedRace, setSelectedRace] = useState<RaceId>('tauri');
  const [selectedGov, setSelectedGov] = useState<string>('junta');

  // Canonical 9 Governments System
  const extendedGovernments = GOVERNMENTS;

  const currentRaceObj = RACES.find((r) => r.id === selectedRace) || RACES[0];
  const currentGovObj = extendedGovernments.find((g) => g.id === selectedGov) || extendedGovernments[0];

  const handleLoginSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    sound.play('success');
    onLogin(usernameInput, selectedRace);
  };

  const handleRegisterFinalize = (e: React.FormEvent) => {
    e.preventDefault();
    sound.play('success');
    onRegister(regUsername, selectedRace, selectedGov, {
      empireName: regEmpireName,
      capitalName: regCapitalName,
      leaderTitle: regLeaderTitle,
      originSector: regOriginSector,
      email: regEmail,
    });
  };

  return (
    <div className="ts-root min-h-screen bg-[#03080f] text-[var(--ts-ink)] flex flex-col justify-between relative overflow-hidden font-sans select-none">
      {/* Backdrop: original key art, drifting slowly, graded darker on the text side */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none" aria-hidden="true">
        <img src={getUiArt('title_keyart')} alt="" className="ts-keyart absolute inset-0 w-full h-full object-cover" />
      </div>
      <div
        aria-hidden="true"
        className={`absolute inset-0 pointer-events-none transition-colors duration-700 ${
          authMode === 'splash' ? 'bg-[#03080f]/20' : 'bg-[#03080f]/75 backdrop-blur-[2px]'
        }`}
      />
      <div aria-hidden="true" className="absolute inset-0 pointer-events-none bg-[linear-gradient(90deg,#03080f_0%,#03080fe6_28%,#03080f80_52%,transparent_78%)]" />
      <div aria-hidden="true" className="absolute inset-0 pointer-events-none bg-[linear-gradient(to_top,#03080f_0%,#03080fcc_14%,transparent_42%),linear-gradient(to_bottom,#03080fcc_0%,transparent_16%)]" />
      <div aria-hidden="true" className="ts-scan absolute inset-0 pointer-events-none" />

      {/* Top bar */}
      <header className="relative z-10 px-5 sm:px-10 pt-5 flex items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <img
            src={getUiArt('emblem')}
            alt="Aetherion Expanse emblem"
            className="w-9 h-9 object-cover border border-[var(--ts-line)]"
          />
          <div className="leading-tight">
            <div className="ts-display font-bold text-sm tracking-[0.28em] uppercase">Aetherion</div>
            <div className="text-[10px] font-mono tracking-[0.24em] text-[var(--ts-dim)] uppercase">Empire at War · v3.5</div>
          </div>
        </div>

        <div className="flex items-center gap-2 sm:gap-3 text-[11px] font-mono">
          <div className="hidden sm:flex items-center gap-2 px-3 py-1.5 border border-emerald-400/25 bg-emerald-400/5 text-emerald-300 tracking-wider uppercase">
            <span className="relative flex w-2 h-2">
              <span className="absolute inset-0 rounded-full bg-emerald-400 animate-ping opacity-60" />
              <span className="relative w-2 h-2 rounded-full bg-emerald-400" />
            </span>
            Realms online
          </div>
          <button
            type="button"
            onClick={() => {
              sound.play('click');
              setShowRootAdminModal(true);
            }}
            className="flex items-center gap-1.5 px-3 py-1.5 border border-white/10 text-[var(--ts-dim)] hover:text-amber-300 hover:border-amber-400/50 transition-colors cursor-pointer uppercase tracking-wider"
            title="Root Admin URL Login Terminal"
          >
            <Key size={12} />
            <span>Admin</span>
          </button>
        </div>
      </header>

      {/* Main Content Area */}
      <main className="relative z-10 flex-1 flex items-center justify-center px-5 sm:px-10 py-8">
        <div className={`w-full ${authMode === 'splash' ? 'max-w-7xl' : 'max-w-5xl'}`}>

          {/* 1. SPLASH / HERO MODE */}
          {authMode === 'splash' && (
            <div className="grid grid-cols-1 lg:grid-cols-[minmax(0,1fr)_340px] gap-10 lg:gap-16 items-end">
              {/* Hero */}
              <div className="max-w-2xl">
                <div className="ts-rise flex items-center gap-3 text-[11px] font-mono tracking-[0.3em] uppercase text-[var(--ts-cyan)]" style={{ animationDelay: '0.05s' }}>
                  <span className="h-px w-10 bg-[var(--ts-cyan)]" />
                  Season 3.5 · <span className="hidden sm:inline">Browser </span>Strategy MMO
                </div>

                <h1 className="ts-display ts-rise mt-5 font-bold uppercase leading-[0.86] tracking-[0.04em]" style={{ animationDelay: '0.15s' }}>
                  <span className="block text-[clamp(3.2rem,9vw,7.5rem)] drop-shadow-[0_6px_30px_rgba(80,170,230,0.35)]">Aetherion</span>
                  <span className="ts-outline block text-[clamp(3.2rem,9vw,7.5rem)]">Expanse</span>
                </h1>

                <p className="ts-rise mt-6 max-w-lg text-[15px] sm:text-base leading-relaxed text-[#c3d6e3]" style={{ animationDelay: '0.3s' }}>
                  Found an empire on a single world. Research, build fleets, colonize across five galaxies,
                  and hold what you take against every other commander in the realm.
                </p>

                <div className="ts-rise mt-9 flex flex-col sm:flex-row sm:items-center gap-3 sm:gap-4" style={{ animationDelay: '0.45s' }}>
                  <button
                    type="button"
                    onClick={() => {
                      sound.play('click');
                      setAuthMode('login');
                    }}
                    className="ts-cta ts-display group flex items-center justify-center gap-3 px-9 py-4 bg-[linear-gradient(180deg,#9fe3ff,#4fb3e3)] text-[#03121e] font-bold text-sm uppercase tracking-[0.22em] hover:brightness-110 transition cursor-pointer shadow-[0_0_40px_rgba(79,179,227,0.35)] focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-[var(--ts-cyan)]"
                  >
                    Enter the Expanse
                    <ArrowRight size={18} className="transition-transform group-hover:translate-x-1" />
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      sound.play('click');
                      setAuthMode('register');
                      setRegStep(1);
                    }}
                    className="ts-cut ts-display flex items-center justify-center gap-2 px-7 py-4 border border-[var(--ts-gold)]/60 bg-[#1a1206]/60 text-[var(--ts-gold)] font-semibold text-sm uppercase tracking-[0.2em] hover:bg-[#2a1c08]/80 hover:border-[var(--ts-gold)] transition-colors cursor-pointer backdrop-blur-sm"
                  >
                    <Crown size={16} />
                    Found an Empire
                  </button>
                </div>

                <button
                  type="button"
                  onClick={() => {
                    sound.play('success');
                    onQuickStart();
                  }}
                  className="ts-rise mt-5 inline-flex items-center gap-2 text-xs font-mono uppercase tracking-[0.2em] text-[var(--ts-dim)] hover:text-white transition-colors cursor-pointer"
                  style={{ animationDelay: '0.55s' }}
                >
                  <Rocket size={13} />
                  <span className="underline decoration-white/20 underline-offset-4">Play as guest</span>
                  <span className="text-white/30 normal-case tracking-normal">— no account needed</span>
                </button>

                {/* Stats line */}
                <dl className="ts-rise mt-12 grid grid-cols-2 sm:grid-cols-4 border-t border-[var(--ts-line)] max-w-xl" style={{ animationDelay: '0.65s' }}>
                  {[
                    { v: '499+', l: 'Star systems' },
                    { v: '5', l: 'Races' },
                    { v: '9', l: 'Governments' },
                    { v: '24/7', l: 'Live universe' },
                  ].map((s, i) => (
                    <div key={s.l} className={`pt-4 pb-1 ${i > 0 ? 'sm:pl-5 sm:border-l border-[var(--ts-line)]' : ''} ${i % 2 === 1 ? 'pl-5 border-l sm:border-l' : ''}`}>
                      <dt className="sr-only">{s.l}</dt>
                      <dd className="ts-display text-2xl font-semibold text-white">{s.v}</dd>
                      <dd className="text-[10px] font-mono uppercase tracking-[0.2em] text-[var(--ts-dim)] mt-0.5">{s.l}</dd>
                    </div>
                  ))}
                </dl>
              </div>

              {/* Side column: realms + races */}
              <aside className="ts-rise space-y-4" style={{ animationDelay: '0.75s' }}>
                <div className="ts-cut bg-[#06111c]/80 border border-[var(--ts-line)] backdrop-blur-md">
                  <div className="px-4 pt-3.5 pb-2 flex items-center justify-between">
                    <span className="text-[10px] font-mono uppercase tracking-[0.24em] text-[var(--ts-dim)]">Choose a realm</span>
                    <Globe size={13} className="text-[var(--ts-cyan)]" />
                  </div>
                  <ul>
                    {TITLE_REALMS.map((realm) => (
                      <li key={realm.value}>
                        <button
                          type="button"
                          onClick={() => {
                            sound.play('click');
                            setSelectedServer(realm.value);
                            setAuthMode('login');
                          }}
                          className="group w-full flex items-center justify-between gap-3 px-4 py-2.5 border-t border-white/5 text-left hover:bg-white/5 transition-colors cursor-pointer"
                        >
                          <span>
                            <span className="ts-display block text-sm font-semibold text-white group-hover:text-[var(--ts-cyan)] transition-colors">{realm.name}</span>
                            <span className="block text-[10px] font-mono text-[var(--ts-dim)] uppercase tracking-wider">{realm.region}</span>
                          </span>
                          <span className="flex items-center gap-2 text-[11px] font-mono text-[var(--ts-dim)]">
                            <span className={`w-1.5 h-1.5 rounded-full ${realm.ping < 60 ? 'bg-emerald-400' : 'bg-amber-400'}`} />
                            {realm.ping}ms
                            <ChevronRight size={14} className="opacity-0 -translate-x-1 group-hover:opacity-100 group-hover:translate-x-0 transition" />
                          </span>
                        </button>
                      </li>
                    ))}
                  </ul>
                </div>

                <div className="ts-cut bg-[#06111c]/80 border border-[var(--ts-line)] backdrop-blur-md p-4">
                  <div className="flex items-center justify-between mb-3">
                    <span className="text-[10px] font-mono uppercase tracking-[0.24em] text-[var(--ts-dim)]">Pick your people</span>
                    <Users size={13} className="text-[var(--ts-gold)]" />
                  </div>
                  <div className="grid grid-cols-5 gap-1.5">
                    {RACES.map((rc) => (
                      <button
                        key={rc.id}
                        type="button"
                        title={`${rc.name}: ${rc.bonusLabel}`}
                        aria-label={`Found an empire as ${rc.name}`}
                        onClick={() => {
                          sound.play('click');
                          setSelectedRace(rc.id);
                          setAuthMode('register');
                          setRegStep(2);
                        }}
                        className="group relative aspect-[3/4] overflow-hidden border border-white/10 hover:border-[var(--ts-gold)] transition-colors cursor-pointer"
                      >
                        <img
                          src={getUiArt(`race_${rc.id}`)}
                          alt=""
                          loading="lazy"
                          className="absolute inset-0 w-full h-full object-cover grayscale-[60%] group-hover:grayscale-0 group-hover:scale-110 transition duration-500"
                        />
                        <span className="absolute inset-0 bg-gradient-to-t from-black/70 to-transparent" />
                      </button>
                    ))}
                  </div>
                  <p className="mt-3 text-[11px] leading-snug text-[var(--ts-dim)]">
                    Each race brings its own combat edge, vault and fleet doctrine.
                  </p>
                </div>
              </aside>
            </div>
          )}

          {/* 2. COMMANDER LOGIN MODE */}
          {authMode === 'login' && (
            <div className="bg-black/90 border border-white/20 p-8 space-y-6 backdrop-blur-xl animate-fade-in max-w-md mx-auto">
              <div className="border-b border-white/10 pb-4 flex justify-between items-center">
                <div>
                  <span className="text-[10px] font-mono text-white/50 uppercase tracking-widest">AUTHENTICATION TERMINAL</span>
                  <h3 className="text-xl font-bold text-white uppercase tracking-wide">Commander Login</h3>
                </div>
                <button
                  type="button"
                  onClick={() => setAuthMode('splash')}
                  className="text-xs font-mono text-white/60 hover:text-white cursor-pointer"
                >
                  ← Back
                </button>
              </div>

              <form onSubmit={handleLoginSubmit} className="space-y-4 text-xs">
                <div>
                  <label className="block text-[11px] font-bold text-white/80 uppercase tracking-wider mb-2">
                    Account Name / Username
                  </label>
                  <div className="relative">
                    <User size={16} className="absolute left-3 top-3 text-white/40" />
                    <input
                      type="text"
                      value={usernameInput}
                      onChange={(e) => setUsernameInput(e.target.value)}
                      required
                      className="w-full bg-white/5 border border-white/20 px-10 py-2.5 text-white placeholder-white/30 text-sm focus:outline-none focus:border-white"
                      placeholder="Account Name..."
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-[11px] font-bold text-white/80 uppercase tracking-wider mb-2">
                    Access Passcode / Key
                  </label>
                  <div className="relative">
                    <Lock size={16} className="absolute left-3 top-3 text-white/40" />
                    <input
                      type="password"
                      value={passwordInput}
                      onChange={(e) => setPasswordInput(e.target.value)}
                      required
                      className="w-full bg-white/5 border border-white/20 px-10 py-2.5 text-white placeholder-white/30 text-sm focus:outline-none focus:border-white"
                      placeholder="••••••••••••"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-[11px] font-bold text-white/80 uppercase tracking-wider mb-2">
                    Select Realm Server
                  </label>
                  <select
                    value={selectedServer}
                    onChange={(e) => setSelectedServer(e.target.value)}
                    className="w-full bg-[#111111] border border-white/20 px-3 py-2.5 text-white text-xs focus:outline-none focus:border-white"
                  >
                    <option>Aetherion Prime (US-East) - 12ms</option>
                    <option>Beta-Centauri (EU-Central) - 45ms</option>
                    <option>Gamma-Orionis (Asia-Pacific) - 110ms</option>
                  </select>
                </div>

                <button
                  type="submit"
                  className="w-full py-3.5 bg-white text-black font-bold text-xs uppercase tracking-widest hover:bg-neutral-200 transition-colors cursor-pointer mt-2"
                >
                  Access Command Terminal →
                </button>
              </form>
            </div>
          )}

          {/* 3. DETAILED EMPIRE REGISTRATION SYSTEM */}
          {authMode === 'register' && (
            <div className="bg-black/95 border border-white/20 p-6 sm:p-8 space-y-6 backdrop-blur-2xl animate-fade-in shadow-2xl">
              {/* Header */}
              <div className="border-b border-white/10 pb-4 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
                <div>
                  <div className="flex items-center gap-2">
                    <span className="px-2 py-0.5 bg-amber-400 text-black font-bold text-[10px] tracking-widest uppercase">
                      STEP {regStep} OF 4
                    </span>
                    <span className="text-[10px] font-mono text-white/50 uppercase tracking-widest">
                      IMPERIAL REGISTRATION & FOUNDING SYSTEM
                    </span>
                  </div>
                  <h3 className="text-xl font-bold text-white uppercase tracking-wide mt-1">
                    {regStep === 1 && '1. Commander & Empire Dossier'}
                    {regStep === 2 && '2. Faction Race & Biological Traits'}
                    {regStep === 3 && '3. Empire Governance & Economic System'}
                    {regStep === 4 && '4. Imperial Founding Dossier Review'}
                  </h3>
                </div>

                <div className="flex items-center gap-3">
                  <button
                    type="button"
                    onClick={() => {
                      if (regStep > 1) setRegStep((prev) => (prev - 1) as any);
                      else setAuthMode('splash');
                    }}
                    className="px-3 py-1.5 border border-white/20 text-xs font-mono text-white/70 hover:text-white hover:border-white cursor-pointer"
                  >
                    ← {regStep === 1 ? 'Cancel' : 'Previous Step'}
                  </button>
                </div>
              </div>

              {/* Progress Steps Bar */}
              <div className="grid grid-cols-4 gap-2 text-center text-xs font-mono border-b border-white/10 pb-4">
                {[
                  { step: 1, label: '1. User Info' },
                  { step: 2, label: '2. Race Selection' },
                  { step: 3, label: '3. Government' },
                  { step: 4, label: '4. Final Review' },
                ].map((s) => (
                  <button
                    key={s.step}
                    type="button"
                    onClick={() => setRegStep(s.step as any)}
                    className={`py-2 px-1 border transition-all cursor-pointer ${
                      regStep === s.step
                        ? 'bg-amber-400 text-black border-amber-400 font-bold'
                        : regStep > s.step
                        ? 'bg-white/10 text-emerald-400 border-emerald-500/30'
                        : 'bg-white/5 text-white/40 border-white/10'
                    }`}
                  >
                    {s.label}
                  </button>
                ))}
              </div>

              {/* STEP 1: USER & EMPIRE PROFILE INPUTS */}
              {regStep === 1 && (
                <div className="space-y-5 text-xs animate-fade-in">
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <div>
                      <label className="block font-bold text-white/80 uppercase tracking-wider mb-1.5 flex items-center gap-1.5">
                        <User size={14} className="text-amber-400" /> Account Name / Username *
                      </label>
                      <input
                        type="text"
                        value={regUsername}
                        onChange={(e) => setRegUsername(e.target.value)}
                        required
                        className="w-full bg-white/5 border border-white/20 px-3 py-2.5 text-white text-sm focus:outline-none focus:border-amber-400"
                        placeholder="e.g. Commander_Stephen"
                      />
                    </div>

                    <div>
                      <label className="block font-bold text-white/80 uppercase tracking-wider mb-1.5 flex items-center gap-1.5">
                        <Mail size={14} className="text-amber-400" /> Subspace Email Frequency *
                      </label>
                      <input
                        type="email"
                        value={regEmail}
                        onChange={(e) => setRegEmail(e.target.value)}
                        required
                        className="w-full bg-white/5 border border-white/20 px-3 py-2.5 text-white text-sm focus:outline-none focus:border-amber-400"
                        placeholder="commander@empire.stargate"
                      />
                    </div>

                    <div>
                      <label className="block font-bold text-white/80 uppercase tracking-wider mb-1.5 flex items-center gap-1.5">
                        <Lock size={14} className="text-amber-400" /> Command Passcode / Key *
                      </label>
                      <input
                        type="password"
                        value={regPassword}
                        onChange={(e) => setRegPassword(e.target.value)}
                        required
                        className="w-full bg-white/5 border border-white/20 px-3 py-2.5 text-white text-sm focus:outline-none focus:border-amber-400"
                        placeholder="••••••••••••"
                      />
                    </div>

                    <div>
                      <label className="block font-bold text-white/80 uppercase tracking-wider mb-1.5 flex items-center gap-1.5">
                        <Crown size={14} className="text-amber-400" /> Leader Title / Honorific *
                      </label>
                      <select
                        value={regLeaderTitle}
                        onChange={(e) => setRegLeaderTitle(e.target.value)}
                        className="w-full bg-[#111111] border border-white/20 px-3 py-2.5 text-white text-xs focus:outline-none focus:border-amber-400"
                      >
                        <option>High Commander</option>
                        <option>Grand Patriarch</option>
                        <option>Supreme System Lord</option>
                        <option>Arch-Director</option>
                        <option>First Prime Regent</option>
                        <option>High Chancellor</option>
                      </select>
                    </div>

                    <div>
                      <label className="block font-bold text-white/80 uppercase tracking-wider mb-1.5 flex items-center gap-1.5">
                        <Building2 size={14} className="text-amber-400" /> Imperial Empire Designation *
                      </label>
                      <input
                        type="text"
                        value={regEmpireName}
                        onChange={(e) => setRegEmpireName(e.target.value)}
                        required
                        className="w-full bg-white/5 border border-white/20 px-3 py-2.5 text-white text-sm focus:outline-none focus:border-amber-400"
                        placeholder="e.g. Terran Imperial Dominion"
                      />
                    </div>

                    <div>
                      <label className="block font-bold text-white/80 uppercase tracking-wider mb-1.5 flex items-center gap-1.5">
                        <Globe size={14} className="text-amber-400" /> Capital Homeworld Name *
                      </label>
                      <input
                        type="text"
                        value={regCapitalName}
                        onChange={(e) => setRegCapitalName(e.target.value)}
                        required
                        className="w-full bg-white/5 border border-white/20 px-3 py-2.5 text-white text-sm focus:outline-none focus:border-amber-400"
                        placeholder="e.g. Homeworld Earth"
                      />
                    </div>
                  </div>

                  <div>
                    <label className="block font-bold text-white/80 uppercase tracking-wider mb-1.5 flex items-center gap-1.5">
                      <Compass size={14} className="text-amber-400" /> Sector Origin & Deployment Quadrant *
                    </label>
                    <select
                      value={regOriginSector}
                      onChange={(e) => setRegOriginSector(e.target.value)}
                      className="w-full bg-[#111111] border border-white/20 px-3 py-2.5 text-white text-xs focus:outline-none focus:border-amber-400"
                    >
                      <option>Galaxy 1: Milky Way Core Sector (01:104:04)</option>
                      <option>Galaxy 2: Pegasus Outer Arm (02:042:08)</option>
                      <option>Galaxy 3: Ida High Asgard Domain (03:012:01)</option>
                      <option>Galaxy 4: Ori Crusader Frontier (04:088:02)</option>
                      <option>Galaxy 5: Deep Space Void Anomaly (05:001:15)</option>
                    </select>
                  </div>

                  <div className="flex justify-end pt-4 border-t border-white/10">
                    <button
                      type="button"
                      onClick={() => {
                        sound.play('click');
                        setRegStep(2);
                      }}
                      className="px-6 py-3 bg-amber-400 text-black font-bold text-xs uppercase tracking-widest hover:bg-amber-300 transition-colors cursor-pointer flex items-center gap-2"
                    >
                      <span>Proceed to Race Selection</span>
                      <ChevronRight size={16} />
                    </button>
                  </div>
                </div>
              )}

              {/* STEP 2: RACE SELECTION SYSTEM */}
              {regStep === 2 && (
                <div className="space-y-5 text-xs animate-fade-in">
                  <p className="text-white/70 text-xs">
                    Choose your sovereign faction race. Each race possesses distinct combat modifiers, specialized planetary bank vaults, and unique fleet doctrines.
                  </p>

                  <div className="grid grid-cols-1 md:grid-cols-5 gap-3">
                    {RACES.map((rc) => {
                      const isSelected = selectedRace === rc.id;
                      return (
                        <div
                          key={rc.id}
                          onClick={() => {
                            sound.play('click');
                            setSelectedRace(rc.id);
                          }}
                          className={`p-4 border text-left cursor-pointer transition-all flex flex-col justify-between ${
                            isSelected
                              ? 'bg-amber-400 text-black border-amber-400 font-bold shadow-lg scale-[1.02]'
                              : 'bg-white/5 text-white/90 border-white/20 hover:border-white/40 hover:bg-white/10'
                          }`}
                        >
                          <div>
                            <img
                              src={getUiArt(`race_${rc.id}`)}
                              alt={`${rc.name} portrait`}
                              loading="lazy"
                              className="w-full aspect-square object-cover border border-white/20 mb-2"
                            />
                            <div className="flex items-center justify-between mb-1">
                              <span className={`text-xs font-extrabold uppercase ${isSelected ? 'text-black' : 'text-white'}`}>
                                {rc.name}
                              </span>
                              {isSelected && <CheckCircle2 size={16} className="text-black" />}
                            </div>
                            <span className={`inline-block px-2 py-0.5 text-[10px] font-bold uppercase mb-2 ${
                              isSelected ? 'bg-black text-amber-400' : 'bg-white/10 text-amber-400'
                            }`}>
                              {rc.bonusLabel}
                            </span>
                            <p className={`text-[11px] leading-relaxed line-clamp-3 ${isSelected ? 'text-neutral-800 font-normal' : 'text-white/60'}`}>
                              {rc.description}
                            </p>
                          </div>

                          <div className={`mt-3 pt-2 border-t text-[10px] font-mono ${isSelected ? 'border-black/20 text-black/80' : 'border-white/10 text-white/50'}`}>
                            Vault: <strong>{rc.bankName}</strong>
                          </div>
                        </div>
                      );
                    })}
                  </div>

                  {/* Detailed Selected Race Breakdown Card */}
                  <div className="p-4 bg-white/5 border border-white/20 space-y-3">
                    <div className="flex items-center justify-between border-b border-white/10 pb-2">
                      <span className="font-bold text-amber-400 uppercase tracking-widest text-xs flex items-center gap-1.5">
                        <Zap size={14} /> DETAILED RACE SPECIFICATIONS: {currentRaceObj.name}
                      </span>
                      <span className="text-white/60 font-mono text-[11px]">Vault Structure: {currentRaceObj.bankName}</span>
                    </div>

                    <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-center font-mono">
                      <div className="p-2 bg-black/40 border border-white/10">
                        <span className="block text-white/50 text-[10px]">ATTACK MODIFIER</span>
                        <span className="font-bold text-emerald-400 text-sm">+{Math.round((currentRaceObj.attackModifier - 1) * 100)}%</span>
                      </div>
                      <div className="p-2 bg-black/40 border border-white/10">
                        <span className="block text-white/50 text-[10px]">DEFENSE MODIFIER</span>
                        <span className="font-bold text-blue-400 text-sm">+{Math.round((currentRaceObj.defenseModifier - 1) * 100)}%</span>
                      </div>
                      <div className="p-2 bg-black/40 border border-white/10">
                        <span className="block text-white/50 text-[10px]">INCOME MODIFIER</span>
                        <span className="font-bold text-amber-400 text-sm">+{Math.round((currentRaceObj.incomeModifier - 1) * 100)}%</span>
                      </div>
                      <div className="p-2 bg-black/40 border border-white/10">
                        <span className="block text-white/50 text-[10px]">COVERT MODIFIER</span>
                        <span className="font-bold text-purple-400 text-sm">+{Math.round((currentRaceObj.covertModifier - 1) * 100)}%</span>
                      </div>
                    </div>
                  </div>

                  <div className="flex justify-between pt-4 border-t border-white/10">
                    <button
                      type="button"
                      onClick={() => setRegStep(1)}
                      className="px-5 py-2.5 border border-white/20 text-white hover:border-white font-bold text-xs uppercase cursor-pointer"
                    >
                      ← Back
                    </button>
                    <button
                      type="button"
                      onClick={() => {
                        sound.play('click');
                        setRegStep(3);
                      }}
                      className="px-6 py-3 bg-amber-400 text-black font-bold text-xs uppercase tracking-widest hover:bg-amber-300 transition-colors cursor-pointer flex items-center gap-2"
                    >
                      <span>Proceed to Government System</span>
                      <ChevronRight size={16} />
                    </button>
                  </div>
                </div>
              )}

              {/* STEP 3: EMPIRE GOVERNMENT SYSTEM */}
              {regStep === 3 && (
                <div className="space-y-5 text-xs animate-fade-in">
                  <p className="text-white/70 text-xs">
                    Select your Empire's governing structure. Government policies directly affect your economic production, research speeds, military strength, and colony expansion efficiency.
                  </p>

                  <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                    {extendedGovernments.map((gov) => {
                      const isSelected = selectedGov === gov.id;
                      return (
                        <div
                          key={gov.id}
                          onClick={() => {
                            sound.play('click');
                            setSelectedGov(gov.id);
                          }}
                          className={`p-4 border text-left cursor-pointer transition-all flex flex-col justify-between ${
                            isSelected
                              ? 'bg-amber-400 text-black border-amber-400 font-bold shadow-lg scale-[1.02]'
                              : 'bg-white/5 text-white/90 border-white/20 hover:border-white/40 hover:bg-white/10'
                          }`}
                        >
                          <div>
                            <div className="flex items-center justify-between mb-1">
                              <span className={`text-xs font-extrabold uppercase ${isSelected ? 'text-black' : 'text-white'}`}>
                                {gov.name}
                              </span>
                              {isSelected && <CheckCircle2 size={16} className="text-black" />}
                            </div>
                            <p className={`text-[11px] leading-relaxed mb-3 ${isSelected ? 'text-neutral-800 font-normal' : 'text-white/60'}`}>
                              {gov.description}
                            </p>
                          </div>

                          <div className={`grid grid-cols-2 gap-1.5 text-[10px] font-mono pt-2 border-t ${
                            isSelected ? 'border-black/20 text-black/90' : 'border-white/10 text-white/70'
                          }`}>
                            <div>Economy: <strong>{Math.round(gov.economyModifier * 100)}%</strong></div>
                            <div>Research: <strong>{Math.round(gov.researchModifier * 100)}%</strong></div>
                            <div>Military: <strong>{Math.round(gov.militaryModifier * 100)}%</strong></div>
                            <div>Colonies: <strong>{Math.round(gov.colonyModifier * 100)}%</strong></div>
                          </div>
                        </div>
                      );
                    })}
                  </div>

                  {/* Detailed Selected Government Breakdown */}
                  <div className="p-4 bg-white/5 border border-white/20 space-y-3">
                    <div className="flex items-center justify-between border-b border-white/10 pb-2">
                      <span className="font-bold text-amber-400 uppercase tracking-widest text-xs flex items-center gap-1.5">
                        <Sliders size={14} /> POLICY BREAKDOWN: {currentGovObj.name}
                      </span>
                    </div>

                    <div className="grid grid-cols-2 sm:grid-cols-6 gap-2 text-center font-mono">
                      <div className="p-2 bg-black/40 border border-white/10">
                        <span className="block text-white/50 text-[9px]">ECONOMY</span>
                        <span className="font-bold text-emerald-400 text-xs">{Math.round(currentGovObj.economyModifier * 100)}%</span>
                      </div>
                      <div className="p-2 bg-black/40 border border-white/10">
                        <span className="block text-white/50 text-[9px]">RESEARCH</span>
                        <span className="font-bold text-blue-400 text-xs">{Math.round(currentGovObj.researchModifier * 100)}%</span>
                      </div>
                      <div className="p-2 bg-black/40 border border-white/10">
                        <span className="block text-white/50 text-[9px]">MILITARY</span>
                        <span className="font-bold text-red-400 text-xs">{Math.round(currentGovObj.militaryModifier * 100)}%</span>
                      </div>
                      <div className="p-2 bg-black/40 border border-white/10">
                        <span className="block text-white/50 text-[9px]">DEFENSE</span>
                        <span className="font-bold text-indigo-400 text-xs">{Math.round(currentGovObj.defenseModifier * 100)}%</span>
                      </div>
                      <div className="p-2 bg-black/40 border border-white/10">
                        <span className="block text-white/50 text-[9px]">COLONY</span>
                        <span className="font-bold text-amber-400 text-xs">{Math.round(currentGovObj.colonyModifier * 100)}%</span>
                      </div>
                      <div className="p-2 bg-black/40 border border-white/10">
                        <span className="block text-white/50 text-[9px]">FLEET COST</span>
                        <span className="font-bold text-purple-400 text-xs">{Math.round(currentGovObj.fleetModifier * 100)}%</span>
                      </div>
                    </div>
                  </div>

                  <div className="flex justify-between pt-4 border-t border-white/10">
                    <button
                      type="button"
                      onClick={() => setRegStep(2)}
                      className="px-5 py-2.5 border border-white/20 text-white hover:border-white font-bold text-xs uppercase cursor-pointer"
                    >
                      ← Back
                    </button>
                    <button
                      type="button"
                      onClick={() => {
                        sound.play('click');
                        setRegStep(4);
                      }}
                      className="px-6 py-3 bg-amber-400 text-black font-bold text-xs uppercase tracking-widest hover:bg-amber-300 transition-colors cursor-pointer flex items-center gap-2"
                    >
                      <span>Review Final Founding Dossier</span>
                      <ChevronRight size={16} />
                    </button>
                  </div>
                </div>
              )}

              {/* STEP 4: FINAL IMPERIAL DOSSIER REVIEW */}
              {regStep === 4 && (
                <form onSubmit={handleRegisterFinalize} className="space-y-5 text-xs animate-fade-in">
                  <div className="p-4 bg-emerald-500/10 border border-emerald-500/30 text-emerald-300 text-xs flex items-center gap-3">
                    <CheckCircle2 size={18} className="text-emerald-400 shrink-0" />
                    <span>Your Imperial Dossier is complete. Review your sovereign configuration below before commissioning your Empire.</span>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4 font-mono">
                    {/* User & Sovereign Details */}
                    <div className="p-4 bg-white/5 border border-white/20 space-y-2">
                      <span className="text-[10px] text-amber-400 font-bold uppercase tracking-widest block border-b border-white/10 pb-1">
                        👑 COMMANDER DOSSIER
                      </span>
                      <div className="flex justify-between text-white/80">
                        <span>Account Name:</span>
                        <strong className="text-white">{regUsername}</strong>
                      </div>
                      <div className="flex justify-between text-white/80">
                        <span>Leader Title:</span>
                        <strong className="text-amber-300">{regLeaderTitle}</strong>
                      </div>
                      <div className="flex justify-between text-white/80">
                        <span>Empire Designation:</span>
                        <strong className="text-white">{regEmpireName}</strong>
                      </div>
                      <div className="flex justify-between text-white/80">
                        <span>Capital World:</span>
                        <strong className="text-emerald-400">{regCapitalName}</strong>
                      </div>
                      <div className="flex justify-between text-white/80">
                        <span>Subspace Frequency:</span>
                        <strong className="text-white/60">{regEmail}</strong>
                      </div>
                      <div className="flex justify-between text-white/80">
                        <span>Origin Sector:</span>
                        <strong className="text-white">{regOriginSector}</strong>
                      </div>
                    </div>

                    {/* Combined Trait Modifiers */}
                    <div className="p-4 bg-white/5 border border-white/20 space-y-2">
                      <span className="text-[10px] text-amber-400 font-bold uppercase tracking-widest block border-b border-white/10 pb-1">
                        ⚡ COMBINED SOVEREIGN MULTIPLIERS
                      </span>
                      <div className="flex justify-between text-white/80">
                        <span>Selected Race:</span>
                        <strong className="text-amber-300 uppercase">{currentRaceObj.name}</strong>
                      </div>
                      <div className="flex justify-between text-white/80">
                        <span>Government Structure:</span>
                        <strong className="text-amber-300 uppercase">{currentGovObj.name}</strong>
                      </div>
                      <div className="flex justify-between text-white/80">
                        <span>Starting Vault:</span>
                        <strong className="text-white">{currentRaceObj.bankName}</strong>
                      </div>
                      <div className="flex justify-between text-white/80">
                        <span>Net Attack Rating:</span>
                        <strong className="text-emerald-400">
                          {Math.round(currentRaceObj.attackModifier * currentGovObj.militaryModifier * 100)}%
                        </strong>
                      </div>
                      <div className="flex justify-between text-white/80">
                        <span>Net Defense Rating:</span>
                        <strong className="text-blue-400">
                          {Math.round(currentRaceObj.defenseModifier * currentGovObj.defenseModifier * 100)}%
                        </strong>
                      </div>
                      <div className="flex justify-between text-white/80">
                        <span>Net Economic Yield:</span>
                        <strong className="text-amber-400">
                          {Math.round(currentRaceObj.incomeModifier * currentGovObj.economyModifier * 100)}%
                        </strong>
                      </div>
                    </div>
                  </div>

                  <div className="flex justify-between pt-4 border-t border-white/10">
                    <button
                      type="button"
                      onClick={() => setRegStep(3)}
                      className="px-5 py-2.5 border border-white/20 text-white hover:border-white font-bold text-xs uppercase cursor-pointer"
                    >
                      ← Back
                    </button>
                    <button
                      type="submit"
                      className="px-8 py-3.5 bg-emerald-500 text-black font-extrabold text-xs uppercase tracking-widest hover:bg-emerald-400 transition-all cursor-pointer flex items-center gap-2 shadow-lg"
                    >
                      <Rocket size={16} />
                      <span>FOUND EMPIRE & LAUNCH FLEET →</span>
                    </button>
                  </div>
                </form>
              )}
            </div>
          )}

        </div>
      </main>

      {/* Footer */}
      <footer className="relative z-10 px-5 sm:px-10 py-4 flex flex-col md:flex-row items-center justify-between gap-3 text-[11px] font-mono text-white/40 border-t border-white/5">
        <div className="flex items-center gap-3 flex-wrap justify-center">
          <span className="text-white/60">Aetherion Expanse: Empire at War</span>
          <span className="hidden sm:inline text-white/20">/</span>
          <span className="hidden sm:inline">Build #9825-OG</span>
        </div>

        <nav className="flex items-center gap-1 flex-wrap justify-center">
          <button
            type="button"
            id="titlescreen-dev-credits-btn"
            onClick={() => {
              sound.play('click');
              setShowCreditsModal(true);
            }}
            className="flex items-center gap-1.5 px-3 py-1.5 hover:text-amber-300 transition-colors cursor-pointer"
            title="View full Development Team Credits (Lead Creator: Stephen)"
          >
            <Award size={12} className="text-amber-400/80" />
            <span>Credits · Lead Architect <span className="text-white/70">Stephen</span></span>
          </button>
          <span className="text-white/15">|</span>
          <button
            type="button"
            id="titlescreen-update-info-btn"
            onClick={() => {
              sound.play('click');
              setPatchModalTab('update');
              setShowPatchModal(true);
            }}
            className="flex items-center gap-1.5 px-3 py-1.5 hover:text-white transition-colors cursor-pointer"
            title="View Version 3.5.0 Update Information"
          >
            <Info size={12} className="text-cyan-400/80" />
            <span>Update info</span>
          </button>
          <span className="text-white/15">|</span>
          <button
            type="button"
            id="titlescreen-patch-info-btn"
            onClick={() => {
              sound.play('click');
              setPatchModalTab('patch');
              setShowPatchModal(true);
            }}
            className="flex items-center gap-1.5 px-3 py-1.5 hover:text-white transition-colors cursor-pointer"
            title="View Master Patch Changelog"
          >
            <Sparkles size={12} className="text-amber-400/80" />
            <span>Patch notes</span>
          </button>
        </nav>
      </footer>

      {/* Development Team Credits Modal */}
      {showCreditsModal && (
        <div className="fixed inset-0 z-50 bg-black/85 backdrop-blur-md flex items-center justify-center p-3 sm:p-6 overflow-y-auto">
          <div className="max-w-5xl w-full my-auto">
            <DevelopmentCreditsView
              isModal={true}
              onCloseModal={() => setShowCreditsModal(false)}
            />
          </div>
        </div>
      )}

      {/* Patch & Update Notes Modal */}
      <PatchNotesModal
        isOpen={showPatchModal}
        onClose={() => setShowPatchModal(false)}
        initialTab={patchModalTab}
        onOpenCredits={() => {
          setShowPatchModal(false);
          setShowCreditsModal(true);
        }}
      />

      {/* Root Admin URL Login & Creation Modal */}
      <RootAdminUrlLoginModal
        isOpen={showRootAdminModal}
        onClose={() => setShowRootAdminModal(false)}
        onAuthSuccess={(session, account) => {
          setShowRootAdminModal(false);
          if (onRootAdminLogin) {
            onRootAdminLogin(session, account);
          } else {
            onLogin(account.username, 'tauri');
          }
        }}
      />
    </div>
  );
};
