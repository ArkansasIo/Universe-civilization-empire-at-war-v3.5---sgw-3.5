"""Render one header banner per page/subpage.

    python3 scripts/art-gen/page_banners.py            # all pages
    python3 scripts/art-gen/page_banners.py tech-tree  # selected ids

Output: public/images/ui-art/pages/<route-id>.webp (1200x509, same as the
section banners). Then run `node scripts/art-gen/gen-page-art-index.mjs`.
"""
from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(__file__))

from motifs import MOTIFS  # noqa: E402
from render_lib import Canvas, seed_of  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'public', 'images', 'ui-art', 'pages')

# Section palettes: glow (line art), alt (second nebula tone), accent (lights, engines).
PALETTES = {
    'overview':     dict(neb=('#0f6a7a', '#7a5a1a', '#1a8a9a'), glow='#4fd8e8', accent='#ffc24a'),
    'resources':    dict(neb=('#7a3a0a', '#3a1a5a', '#a85a1a'), glow='#ffa040', accent='#ffe08a'),
    'facilities':   dict(neb=('#1a3a5a', '#7a3a0a', '#2a5a8a'), glow='#5ab4ff', accent='#ff9a3a'),
    'research':     dict(neb=('#0a4a7a', '#4a1a7a', '#2a8ab4'), glow='#5ae0ff', accent='#c08aff'),
    'shipyard':     dict(neb=('#0a2a6a', '#6a2a0a', '#1a4a9a'), glow='#6ab0ff', accent='#ff9040'),
    'workforce':    dict(neb=('#6a1a0a', '#1a2a4a', '#8a3a1a'), glow='#ff7a4a', accent='#ffd27a'),
    'defenses':     dict(neb=('#0a5a4a', '#0a2a5a', '#1a8a6a'), glow='#4affc8', accent='#7ac8ff'),
    'fleet':        dict(neb=('#0a2a5a', '#3a1a5a', '#1a5a9a'), glow='#7ac0ff', accent='#ffa04a'),
    'galaxy':       dict(neb=('#4a0a6a', '#0a2a6a', '#8a1a8a'), glow='#d07aff', accent='#7ae0ff'),
    'empire':       dict(neb=('#0a5a3a', '#0a3a5a', '#2a7a4a'), glow='#5affa0', accent='#ffd25a'),
    'merchant':     dict(neb=('#6a5a0a', '#0a4a3a', '#8a6a1a'), glow='#ffd84a', accent='#5affb0'),
    'alliance':     dict(neb=('#0a1a6a', '#5a4a0a', '#1a3a9a'), glow='#6a9aff', accent='#ffd24a'),
    'intelligence': dict(neb=('#0a4a2a', '#0a2a3a', '#1a6a3a'), glow='#4aff7a', accent='#c8ff5a'),
    'officers':     dict(neb=('#6a0a1a', '#5a3a0a', '#8a1a2a'), glow='#ff5a6a', accent='#ffd24a'),
    'store':        dict(neb=('#6a0a5a', '#2a0a6a', '#9a1a8a'), glow='#ff6ad8', accent='#b48aff'),
    'admin':        dict(neb=('#5a0a0a', '#1a1a2a', '#7a1a1a'), glow='#ff5a4a', accent='#ffb04a'),
}

# route id -> (section palette, motif, motif kwargs)
PAGES = {
    # overview
    'dashboard': ('overview', 'planet', dict(kind='terra', moons=2)),
    'civilization': ('overview', 'population', {}),
    'government-system': ('overview', 'crown', {}),
    'missions': ('overview', 'missions', {}),
    'codex-doc': ('overview', 'codex', {}),
    'dev-credits': ('overview', 'dev', {}),
    # resources
    'resources': ('resources', 'crystals', {}),
    'stash-vaults': ('resources', 'vault', {}),
    'income': ('resources', 'miners', {}),
    'storage-upgrades': ('resources', 'factory', {}),
    'power-grid': ('resources', 'power', {}),
    'aic-system': ('resources', 'gears', {}),
    'factories': ('resources', 'factory', {}),
    # facilities
    'master-upgrades': ('facilities', 'station', {}),
    'construction-yard': ('facilities', 'blueprint', {}),
    'tempering-forge': ('facilities', 'anvil', {}),
    'shipyard': ('facilities', 'capital', dict(hull='cruiser', size=300)),
    'tech-library': ('facilities', 'codex', {}),
    'megastructures': ('facilities', 'planet', dict(kind='gas', rings=True, moons=0)),
    'repair': ('facilities', 'gears', {}),
    'space-stations': ('facilities', 'station', {}),
    # research
    'tech-tree': ('research', 'tech_tree', {}),
    'tech-archive': ('research', 'codex', {}),
    'eve-blueprints': ('research', 'blueprint', {}),
    'tech-offense': ('research', 'turrets', {}),
    'tech-defense': ('research', 'shield_dome', {}),
    'tech-covert': ('research', 'radar', {}),
    'tech-anti-covert': ('research', 'network', {}),
    # shipyard
    'unit-roster-90': ('shipyard', 'fleet', dict(count=11)),
    'ship-fitting': ('shipyard', 'blueprint', {}),
    'unit-production': ('shipyard', 'factory', {}),
    'units': ('shipyard', 'fleet', dict(count=8, hull='fighter')),
    'super-units': ('shipyard', 'capital', dict(size=420)),
    'miners': ('shipyard', 'miners', {}),
    'hyperspace-systems': ('shipyard', 'wormhole', {}),
    'ship': ('shipyard', 'capital', dict(size=380)),
    'modules': ('shipyard', 'gears', {}),
    # workforce
    'workforce-academy': ('workforce', 'population', {}),
    'academy-enlistment': ('workforce', 'profile', {}),
    'workforce-roster': ('workforce', 'cards', {}),
    'academy-wings': ('workforce', 'fleet', dict(count=6, hull='fighter')),
    'academy-drills': ('workforce', 'clock', {}),
    # defenses
    'defenses': ('defenses', 'turrets', {}),
    'shields': ('defenses', 'shield_dome', {}),
    'weapons': ('defenses', 'turrets', {}),
    'armors': ('defenses', 'vault', {}),
    # fleet
    'targets': ('fleet', 'fleet', dict(count=9)),
    'expeditions': ('fleet', 'wormhole', {}),
    'nemesis-system': ('fleet', 'boss', {}),
    'spy': ('fleet', 'radar', {}),
    'sabotage': ('fleet', 'network', {}),
    'attack-log': ('fleet', 'terminal', {}),
    'military-stats': ('fleet', 'leaderboard', {}),
    # galaxy
    'universe': ('galaxy', 'universe', {}),
    'nms-universe': ('galaxy', 'galaxy', {}),
    'add-worlds-bosses': ('galaxy', 'boss', {}),
    'exploration': ('galaxy', 'planet', dict(kind='violet', moons=1)),
    'stargate-network': ('galaxy', 'stargate', {}),
    'gate-tokens': ('galaxy', 'wormhole', {}),
    'stargate-relics': ('galaxy', 'artifact', {}),
    'stargate-system-lords': ('galaxy', 'crown', {}),
    'stargate-npc-races': ('galaxy', 'galaxy', {}),
    # empire
    'planet-list': ('empire', 'planet', dict(kind='terra', moons=3)),
    'planet-bonuses': ('empire', 'universe', {}),
    'planet-power': ('empire', 'power', {}),
    'planet-defenses': ('empire', 'shield_dome', {}),
    'moon-bases': ('empire', 'moon_base', {}),
    'life-support': ('empire', 'biodome', {}),
    'population': ('empire', 'population', {}),
    'hazards': ('empire', 'hazard', {}),
    'colonial-plunge': ('empire', 'planet', dict(kind='lava', moons=0)),
    'stellar-encyclopedia': ('empire', 'codex', {}),
    'planetary-invasion': ('empire', 'invasion', {}),
    # merchant
    'resource-exchange': ('merchant', 'crystals', dict(market=True)),
    'bank-vault': ('merchant', 'vault', {}),
    'weapon-market': ('merchant', 'blueprint', {}),
    'mercenary-market': ('merchant', 'mercenary', {}),
    # alliance
    'alliances': ('alliance', 'station', {}),
    'mmorpg-ogame': ('alliance', 'boss', {}),
    'diplomacy': ('alliance', 'handshake', {}),
    'messages': ('alliance', 'comms', {}),
    'galactic-news': ('alliance', 'news', {}),
    'rankings': ('alliance', 'leaderboard', {}),
    # intelligence
    'spy-log': ('intelligence', 'terminal', {}),
    'enemy-intelligence': ('intelligence', 'radar', {}),
    'intel-codex': ('intelligence', 'codex', {}),
    # officers
    'commander-hq': ('officers', 'profile', {}),
    'commander-gacha': ('officers', 'cards', {}),
    'player-profile': ('officers', 'profile', {}),
    'race': ('officers', 'crown', {}),
    'vacation': ('officers', 'sanctuary', {}),
    'ascension': ('officers', 'ascension', {}),
    'account-settings': ('officers', 'gears', {}),
    'account-profiles': ('officers', 'cards', {}),
    # store
    'store-battlepass': ('store', 'store', {}),
    # admin
    'admin-dashboard': ('admin', 'terminal', {}),
    'turn-system': ('admin', 'clock', {}),
    'admin-empire-history': ('admin', 'codex', {}),
    'admin-universe': ('admin', 'universe', {}),
    'admin-users': ('admin', 'profile', {}),
    'admin-crown': ('admin', 'crown', {}),
    'admin-bans': ('admin', 'vault', {}),
    'admin-planets': ('admin', 'planet', dict(kind='ice', moons=2)),
    'admin-fleets': ('admin', 'radar', {}),
    'admin-debris': ('admin', 'hazard', {}),
    'admin-tickets': ('admin', 'comms', {}),
    'admin-security': ('admin', 'shield_dome', {}),
    'admin-events': ('admin', 'galaxy', {}),
    'admin-cheats': ('admin', 'terminal', {}),
    'admin-operations': ('admin', 'gears', {}),
    'cron-jobs': ('admin', 'clock', {}),
    'cron-cli': ('admin', 'terminal', {}),
    'admin-maintenance': ('admin', 'network', {}),
}


def render(page_id: str) -> str:
    section, motif, kw = PAGES[page_id]
    pal = PALETTES[section]
    cv = Canvas(1200, 509, seed_of('page:' + page_id))
    cv.nebula(*pal['neb'])
    cv.stars()
    MOTIFS[motif](cv, {'glow': pal['glow'], 'alt': pal['neb'][1], 'accent': pal['accent']}, **kw)
    path = os.path.join(OUT, f'{page_id}.webp')
    cv.finish(path)
    return path


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    ids = sys.argv[1:] or list(PAGES)
    with ProcessPoolExecutor() as ex:
        for p in ex.map(render, ids):
            print(os.path.relpath(p, ROOT))
