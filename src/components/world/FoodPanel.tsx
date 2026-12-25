import { useState } from 'react';
import { Coffee, PackageOpen, Sandwich } from 'lucide-react';
import { CAFE_VENDOR, FOOD, FOOD_ATLAS, foodTile, resalePrice, rpgHp, RPG_MAX_HP, type FoodId, type FoodInventory } from '../../shared/world/food';
import './FoodPanel.css';

const drinks = ['cafe', 'the', 'eau', 'jus'] as const;
const snacks = ['ramen', 'sandwich', 'pomme', 'beignet'] as const;
const shelves = [
  { title: 'Boissons', icon: Coffee, ids: drinks },
  { title: 'À grignoter', icon: Sandwich, ids: snacks },
];
type Trade = 'acheter' | 'vendre';

function FoodIcon({ id }: { id: FoodId }) {
  const [col, row] = foodTile(id);
  return <span aria-hidden="true" className="food-icon" style={{
    backgroundImage: `url(${FOOD_ATLAS})`, backgroundSize: '800% 600%',
    backgroundPosition: `${100*col/7}% ${100*row/5}%`,
  }} />;
}

/** Pictos dessinés (public/assets/ui/economie.png) : crédit, acheter, vendre, sac. */
function Picto({ n, size }: { n: 0 | 1 | 2 | 3; size: number }) {
  return <span aria-hidden="true" className="food-picto" style={{ width: size, height: size, backgroundPosition: `${100*n/3}% 0` }} />;
}

/** Mine du barista (public/assets/ui/barista.png) : 0 neutre, 1 sourire, 2 merci, 3 désolé. */
function mine(pending: boolean, refus: boolean, notice?: string): 0 | 1 | 2 | 3 {
  if (pending) return 0;
  if (refus) return 3;
  if (!notice) return 1;
  return /vendu|ajouté/.test(notice) ? 2 : 3;
}

export function FoodPanel({ inventory, trade, consume, pending = false, notice }: {
  inventory?: FoodInventory; trade?: (kind: Trade, item: FoodId) => void; consume?: (item: FoodId) => void; pending?: boolean; notice?: string;
}) {
  const [mode, setMode] = useState<Trade>('acheter');
  const [refus, setRefus] = useState(false);
  const [recentSale, setRecentSale] = useState<FoodId>();
  if (!inventory) return <p role="status" className="text-sm text-slate-300">{notice || 'Inventaire en cours de chargement…'}</p>;
  const stocked = [...drinks, ...snacks].some(id => inventory.items[id]);
  const buying = !!trade && mode === 'acheter';
  return <section aria-label={trade ? 'Produits du comptoir' : 'Nourriture et boissons'} className="food-panel">
    <header className="food-sign">
      {trade
        ? <span className="food-barista" aria-hidden="true" style={{ backgroundPosition: `${100*mine(pending, refus, notice)/3}% 0` }} />
        : <span className="food-stamp" aria-hidden="true"><Picto n={3} size={32} /></span>}
      <div>
        <p className="food-kicker">{trade ? CAFE_VENDOR.name : 'Dans ton sac'}</p>
        <h3>{trade ? 'La carte du café' : 'Nourriture et boissons'}</h3>
      </div>
      <span className="food-credits"><Picto n={0} size={20} /><strong>{inventory.credits}</strong> crédits</span>
    </header>
    {!trade && <div className="food-hint" role="status">Vie : {rpgHp(inventory)} / {RPG_MAX_HP} PV · {pending ? 'Soin en cours…' : notice || 'Récupère des PV en consommant un objet.'}</div>}
    {trade && <>
      <div className="food-trade" role="group" aria-label="Échanges avec le barista">
        <button type="button" aria-pressed={mode === 'acheter'} onClick={() => { setMode('acheter'); setRefus(false); }}>
          <Picto n={1} size={26} /> Acheter
        </button>
        <button type="button" aria-pressed={mode === 'vendre'} onClick={() => { setMode('vendre'); setRefus(false); }}>
          <Picto n={2} size={26} /> Vendre
        </button>
      </div>
      <p className="food-hint">{buying ? 'L’achat va directement dans ton sac.' : 'Le barista reprend tes objets à moitié prix, arrondi à l’inférieur.'}</p>
      <p role="status" className="food-notice">{pending ? 'Échange en cours…' : notice || ''}</p>
    </>}
    {!stocked && !buying && <div className="food-empty">
      <PackageOpen size={24} aria-hidden="true" />
      <div><strong>{trade ? 'Rien à vendre.' : 'Ton sac est vide.'}</strong><p>{trade
        ? 'Ramasse des objets au Parc ou au Parvis, puis rapporte-les ici.'
        : 'Passe au comptoir du Root Café ou explore le Parc des Daemons.'}</p></div>
    </div>}
    {shelves.map(({title, icon: Icon, ids}) => {
      // En vente, on garde les cases visibles et inactives après le dernier objet
      // d’une pile : le focus clavier ne disparaît pas après un échange.
      const visible = buying ? ids : ids.filter(id => inventory.items[id] || (trade && recentSale === id));
      if (!visible.length) return null;
      return <div key={title} className="food-shelf">
        <h4><Icon size={15} aria-hidden="true" />{title}</h4>
        <ul className="food-grid">
          {visible.map(id => {
            const count = inventory.items[id] ?? 0;
            const price = buying ? FOOD[id].price : resalePrice(id);
            const blocked = buying ? count >= 99 ? 'Sac plein' : inventory.credits < price ? 'Solde insuffisant' : null : !count ? 'Absent du sac' : null;
            const credits = price === 1 ? '1 crédit' : `${price} crédits`;
            return <li key={id} className="food-card">
              <div className="food-tray"><FoodIcon id={id} /></div>
              <strong className="food-name">{FOOD[id].name}</strong>
              {count > 0 && <span className="food-count" aria-label={`Quantité : ${count}`}>×{count}</span>}
              {!trade && consume && <button type="button" className="food-buy" aria-label={`Consommer ${FOOD[id].name} (+${FOOD[id].heal} PV)`} disabled={pending || !count || rpgHp(inventory) >= RPG_MAX_HP} onClick={() => consume(id)}>+{FOOD[id].heal} PV · Consommer</button>}
              {trade && <>
                <button type="button" className={'food-buy' + (buying ? '' : ' food-sell')}
                  aria-label={`${buying ? 'Acheter' : 'Vendre'} ${FOOD[id].name} pour ${credits}`}
                  aria-disabled={pending || !!blocked} onClick={() => {
                    if (pending) return;
                    setRefus(!!blocked);
                    if (blocked) return;
                    if (mode === 'vendre') setRecentSale(id);
                    trade(mode, id);
                  }}>
                  <Picto n={0} size={16} /> {buying ? '' : '+'}{credits}
                </button>
                {blocked && <small className="food-short">{blocked}</small>}
              </>}
            </li>;
          })}
        </ul>
      </div>;
    })}
  </section>;
}
