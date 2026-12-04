import { useState } from "preact/hooks";
import { Button, Panel, PanelTitle, cx } from "../../components/ui.jsx";
import { GIFTS } from "../../constants.js";
import { Field, PendingMark, Switch } from "./controls.jsx";

const DEFAULTS = Object.fromEntries(GIFTS.map(([k, , v]) => [k, v]));

// Mode Noël et chances de chaque cadeau du père Noël (0 : il ne tombe plus jamais).
// Les réglettes bougent ici, puis « Appliquer » envoie toutes les chances d'un coup.
export function GiftsCard({ value, pending, set, disabled }) {
  const [moved, setMoved] = useState({});
  const odds = { ...DEFAULTS, ...(value("gift_odds") || {}), ...moved };
  const total = GIFTS.reduce((n, [k]) => n + odds[k], 0);
  const used = total ? odds : DEFAULTS;                     // tout à 0 : chances par défaut
  const usedTotal = GIFTS.reduce((n, [k]) => n + used[k], 0);
  const apply = (next) => {
    setMoved({});
    set({ gift_odds: next });
  };
  return (
    <Panel class="grid gap-4 p-4 md:p-5 xl:col-span-2">
      <PanelTitle icon="gift">Noël</PanelTitle>
      <Field label="Mode Noël" hint="Tenue de fête, neige, traîneau et cadeaux du père Noël." pending={pending.christmas}>
        <Switch label="Mode Noël" value={value("christmas")} disabled={disabled} onChange={(v) => set({ christmas: v })} />
      </Field>
      <div class="grid gap-3">
        <div>
          <div class="font-bold">Contenu des cadeaux</div>
          <div class="text-sm text-ink-soft">
            {total ? "Mets 0 pour qu'un cadeau ne tombe plus jamais." : "Tout est à 0 : les cadeaux reprennent les chances par défaut."}
          </div>
        </div>
        {GIFTS.map(([k, label]) => (
          <label key={k} class="grid grid-cols-[minmax(0,1fr)_3rem] items-center gap-x-2 gap-y-0.5 sm:grid-cols-[10rem_minmax(0,1fr)_3.5rem] sm:gap-3">
            <span class={cx("col-span-2 sm:col-span-1", k in moved && "font-bold")}>{label}</span>
            <input type="range" min={0} max={100} step={5} disabled={disabled} class="w-full min-w-0" aria-label={label}
                   value={odds[k]} onInput={(e) => { const v = Number(e.currentTarget.value); setMoved((m) => ({ ...m, [k]: v })); }} />
            <span class="text-right tabular-nums">{Math.round((100 * used[k]) / usedTotal)} %</span>
          </label>
        ))}
        <div class="flex flex-wrap items-center gap-2.5">
          <Button variant="primary" size="sm" disabled={disabled || !Object.keys(moved).length}
                  onClick={() => apply(Object.fromEntries(GIFTS.map(([k]) => [k, odds[k]])))}>Appliquer</Button>
          <Button size="sm" disabled={disabled} onClick={() => apply(DEFAULTS)}>Par défaut</Button>
          <PendingMark p={pending.gift_odds} />
        </div>
      </div>
    </Panel>
  );
}
