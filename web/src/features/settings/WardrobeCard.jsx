import { Button, Panel, PanelTitle, control, cx } from "../../components/ui.jsx";
import { ACCESSORY_SLOTS } from "../../constants.js";
import { Field } from "./controls.jsx";

// Tenue du chat : un accessoire (ou aucun) par emplacement. On envoie toujours la tenue entière.
export function WardrobeCard({ value, pending, set, disabled }) {
  const outfit = value("accessories") || {};
  const wear = (next) => set({ accessories: Object.fromEntries(Object.entries(next).filter(([, v]) => v)) });
  const surprise = () => wear(Object.fromEntries(ACCESSORY_SLOTS.map(([slot, , items]) =>
    [slot, Math.random() < 0.7 ? items[Math.floor(Math.random() * items.length)][0] : null])));
  return (
    <Panel class="grid gap-4 p-4 md:p-5 xl:col-span-2">
      <PanelTitle icon="hat">Garde-robe</PanelTitle>
      <p class="-mt-2 text-sm text-ink-soft">Un accessoire par emplacement, il le porte dans toutes ses positions.</p>
      {ACCESSORY_SLOTS.map(([slot, label, items], i) => (
        <Field stack key={slot} label={label} pending={i === 0 ? pending.accessories : null}>
          <select value={outfit[slot] || ""} disabled={disabled} aria-label={label}
                  class={cx(control, "w-full py-1.5 sm:w-auto")}
                  onChange={(e) => wear({ ...outfit, [slot]: e.currentTarget.value })}>
            <option value="">Aucun</option>
            {items.map(([item, text]) => <option value={item}>{text}</option>)}
          </select>
        </Field>
      ))}
      <div class="flex flex-wrap gap-2">
        <Button size="sm" icon="star" disabled={disabled} onClick={surprise}>Au hasard</Button>
        <Button size="sm" disabled={disabled || !Object.keys(outfit).length} onClick={() => wear({})}>Tout enlever</Button>
      </div>
    </Panel>
  );
}
