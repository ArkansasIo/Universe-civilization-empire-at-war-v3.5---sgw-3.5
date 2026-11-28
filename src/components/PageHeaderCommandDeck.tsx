import React from 'react';
import {
  Globe,
  Boxes,
  Building2,
  FlaskConical,
  Rocket,
  Shield,
  Swords,
  Orbit,
  Crown,
  Scale,
  Users,
  Eye,
  Award,
  Gem,
  Terminal,
  ChevronRight,
  Clock,
  Zap,
  Activity,
  Compass,
  Sparkles,
  RotateCw,
} from 'lucide-react';
import { sound } from '../sound';
import { getUiArt } from '../utils/gameImages';
import { getPageArt } from '../utils/pageArt';
import { PlayerProfile, PlayerResources } from '../types';
import { OGAME_NAV_SECTIONS, OGameNavSection } from './Sidebar';

// Pages that are not in the sidebar menu but still render under this header.
const OFF_MENU_ROUTES: Record<string, { kicker: string; title: string }> = {
  'nms-universe': { kicker: 'GALAXY', title: 'Procedural Universe Explorer' },
  'planetary-invasion': { kicker: 'EMPIRE', title: 'Planetary Invasion' },
  'dev-credits': { kicker: 'OVERVIEW', title: 'Development Credits' },
  account: { kicker: 'OFFICERS', title: 'Account Settings' },
  'account-info': { kicker: 'OFFICERS', title: 'Account Settings' },
  'cron-logs': { kicker: 'ADMIN', title: 'Cron Scheduler' },
  'empire-history': { kicker: 'ADMIN', title: 'Empire History Chronicle' },
  plunge: { kicker: 'EMPIRE', title: 'Colonial Plunge System' },
};

interface PageHeaderCommandDeckProps {
  activeRoute: string;
  onNavigate: (route: string) => void;
  profile: PlayerProfile;
  resources: PlayerResources;
  onProcessTurn?: (turns: number) => void;
  onUpdateAllSystems?: () => void;
  planetsCount?: number;
}

export const PageHeaderCommandDeck: React.FC<PageHeaderCommandDeckProps> = ({
  activeRoute,
  onNavigate,
  profile,
  resources,
  onProcessTurn,
  onUpdateAllSystems,
  planetsCount = 1,
}) => {
  // Find current section
  const currentSection: OGameNavSection | undefined = OGAME_NAV_SECTIONS.find((sec) =>
    sec.items.some((item) => item.id === activeRoute)
  );

  const activeItem = currentSection?.items.find((item) => item.id === activeRoute);

  // Each page has its own banner; fall back to the section banner. Routes reached
  // outside the menu (footer, in-page links) still get their page art and a title.
  const bannerArt = getPageArt(activeRoute) ?? (currentSection ? getUiArt(`sections/${currentSection.id}`) : undefined);
  const bannerKicker = currentSection?.ogameName ?? OFF_MENU_ROUTES[activeRoute]?.kicker ?? 'UNIVERSE COMMAND';
  const bannerTitle = activeItem?.label ?? currentSection?.label ?? OFF_MENU_ROUTES[activeRoute]?.title;

  const SectionIcon = currentSection?.icon || Compass;

  const handleTurnClick = (count: number) => {
    sound.play('click');
    if (onProcessTurn) {
      onProcessTurn(count);
    }
  };

  return (
    <div
      id="page-header-command-deck"
      className="border border-[#dedede] bg-white shadow-xs overflow-hidden transition-all duration-200"
    >
      {/* Section key art strip */}
      {bannerArt && bannerTitle && (
        <div className="relative h-24 sm:h-32 overflow-hidden border-b border-[#111111]">
          <img
            key={bannerArt}
            src={bannerArt}
            alt=""
            onError={(e) => {
              // Missing page art: show the section banner instead of a broken image.
              const fallback = currentSection ? getUiArt(`sections/${currentSection.id}`) : '';
              if (fallback && e.currentTarget.src !== new URL(fallback, window.location.href).href) e.currentTarget.src = fallback;
            }}
            className="absolute inset-0 w-full h-full object-cover"
          />
          <div className="absolute inset-0 bg-gradient-to-r from-[#050b13]/85 via-[#050b13]/30 to-transparent" />
          <div className="absolute left-4 bottom-3 text-white">
            <div className="text-[10px] font-mono font-bold uppercase tracking-[0.2em] text-amber-300">
              {bannerKicker}
            </div>
            <div className="text-lg sm:text-2xl font-black uppercase tracking-wide drop-shadow">
              {bannerTitle}
            </div>
          </div>
        </div>
      )}

      {/* Top Banner: Breadcrumb, Sector Telemetry, and Rapid Turn Controls */}
      <div className="p-3.5 sm:p-4 bg-gradient-to-r from-neutral-50 via-white to-neutral-50 border-b border-[#eeeeee] flex flex-col md:flex-row md:items-center justify-between gap-3">
        <div className="flex items-start sm:items-center gap-3">
          <div className="w-9 h-9 sm:w-10 sm:h-10 rounded-xs bg-[#111111] text-white flex items-center justify-center shrink-0 shadow-xs">
            <SectionIcon size={18} className="text-amber-400" />
          </div>

          <div>
            <div className="flex items-center gap-1.5 text-[10px] font-mono font-bold uppercase tracking-wider text-[#666666]">
              <span>UNIVERSE COMMAND</span>
              <ChevronRight size={10} className="text-[#999999]" />
              <span className="text-[#111111] font-semibold">
                {currentSection ? currentSection.label : 'DOMINION SECTOR'}
              </span>
              {activeItem && (
                <>
                  <ChevronRight size={10} className="text-[#999999]" />
                  <span className="text-amber-600 font-bold">{activeItem.label}</span>
                </>
              )}
            </div>

            <h1 className="text-lg sm:text-xl font-bold tracking-tight text-[#111111] mt-0.5 flex items-center gap-2">
              <span>{activeItem ? activeItem.label : 'Strategic Control Console'}</span>
              <span className="inline-flex items-center gap-1 text-[9px] font-mono px-1.5 py-0.5 bg-emerald-50 text-emerald-700 border border-emerald-300 font-bold uppercase rounded-2xs">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
                ONLINE
              </span>
            </h1>
          </div>
        </div>

        {/* Telemetry Status & Rapid Chrono Turn Engine Controls */}
        <div className="flex flex-wrap items-center gap-2 self-start md:self-auto font-mono text-xs">
          {/* Quick World & Turn Metrics */}
          <div className="flex items-center gap-2 px-2.5 py-1.5 bg-[#fafafa] border border-[#e5e5e5] rounded-xs text-[11px]">
            <span className="text-[#777777] flex items-center gap-1">
              <Clock size={11} className="text-amber-500" />
              Turns:
            </span>
            <strong className="text-[#111111] font-bold font-mono">
              {resources.attackTurns ?? 100} / 100
            </strong>
            <span className="text-[#888888] text-[9px]">(+6/min)</span>
          </div>

          {/* Quick Advance Turn Actions */}
          {onProcessTurn && (
            <div className="flex items-center gap-1">
              <button
                type="button"
                onClick={() => handleTurnClick(1)}
                className="px-2 py-1.5 bg-white hover:bg-[#111111] hover:text-white border border-[#cccccc] hover:border-[#111111] text-[10px] font-bold uppercase transition-colors cursor-pointer rounded-xs"
                title="Execute 1 Empire Turn"
              >
                +1 Turn
              </button>
              <button
                type="button"
                onClick={() => handleTurnClick(5)}
                className="px-2 py-1.5 bg-amber-50 hover:bg-amber-500 hover:text-white border border-amber-300 hover:border-amber-600 text-amber-900 text-[10px] font-bold uppercase transition-colors cursor-pointer rounded-xs"
                title="Execute 5 Empire Turns"
              >
                +5 Turns
              </button>
              <button
                type="button"
                onClick={() => handleTurnClick(10)}
                className="px-2.5 py-1.5 bg-[#111111] hover:bg-[#333333] text-amber-400 text-[10px] font-bold uppercase transition-colors cursor-pointer rounded-xs shadow-2xs"
                title="Execute 10 Empire Turns"
              >
                ⚡ +10 Turns
              </button>
            </div>
          )}

          {/* Universal UPDATE ALL SYSTEMS Action Button */}
          <button
            type="button"
            id="deck-update-all-systems-btn"
            onClick={() => {
              sound.play('confirm');
              if (onUpdateAllSystems) {
                onUpdateAllSystems();
              } else if (onProcessTurn) {
                onProcessTurn(1);
              }
            }}
            className="flex items-center gap-1.5 px-2.5 py-1.5 bg-gradient-to-r from-emerald-600 to-teal-700 hover:from-emerald-500 hover:to-teal-600 text-white font-mono text-[10px] font-extrabold uppercase rounded-xs border border-emerald-500/50 shadow-2xs cursor-pointer transition-all hover:scale-[1.02] active:scale-[0.98]"
            title="Synchronize & Update All Imperial Systems (Mines, Factories, Shipyards, R&D Labs, Gate Relays, Bank Vault)"
          >
            <RotateCw size={11} className="text-emerald-200" />
            <span className="hidden sm:inline">UPDATE ALL SYSTEMS</span>
            <span className="sm:hidden">UPDATE ALL</span>
          </button>

          {/* Turn Engine Link Shortcut */}
          <button
            type="button"
            onClick={() => {
              sound.play('click');
              onNavigate('turn-system');
            }}
            className="p-1.5 bg-white hover:bg-neutral-100 border border-[#cccccc] text-[#444444] rounded-xs cursor-pointer"
            title="Open Turn Engine Matrix"
          >
            <Zap size={14} className="text-amber-500" />
          </button>
        </div>
      </div>

      {/* Sibling Subpages Navigation Ribbon */}
      {currentSection && currentSection.items.length > 1 && (
        <div className="px-3 sm:px-4 py-2 bg-white border-t border-[#f0f0f0] overflow-x-auto no-scrollbar scroll-smooth">
          <div className="flex items-center gap-1.5 min-w-max text-xs">
            <span className="text-[10px] font-bold uppercase font-mono text-[#888888] mr-1 shrink-0 flex items-center gap-1">
              <span>{currentSection.ogameName} DIRECTIVES:</span>
            </span>

            {currentSection.items.map((item, index) => {
              const isActive = item.id === activeRoute;
              return (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => {
                    if (!isActive) {
                      sound.play('click');
                      onNavigate(item.id);
                    }
                  }}
                  className={`flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-xs transition-all cursor-pointer select-none ${
                    isActive
                      ? 'bg-[#111111] text-white shadow-xs font-bold'
                      : 'bg-[#f5f5f5] text-[#444444] hover:bg-[#e8e8e8] hover:text-[#111111] border border-[#e5e5e5]'
                  }`}
                >
                  <span
                    className={`text-[9.5px] font-mono ${
                      isActive ? 'text-amber-400 font-bold' : 'text-[#888888]'
                    }`}
                  >
                    0{index + 1}.
                  </span>
                  <span>{item.label}</span>
                </button>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
};
