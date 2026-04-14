type ToggleProps = {
  checked: boolean;
  onChange: (checked: boolean) => void;
  label?: string;
  id?: string;
};

export function Toggle({ checked, onChange, label, id }: ToggleProps) {
  return (
    <label className="flex items-center justify-between cursor-pointer group" htmlFor={id}>
      {label && (
        <span className="text-sm text-txt-2 group-hover:text-txt transition-colors">{label}</span>
      )}
      <button
        id={id}
        type="button"
        role="switch"
        aria-checked={checked}
        onClick={() => onChange(!checked)}
        className="toggle-switch"
        data-checked={checked}
      />
    </label>
  );
}
