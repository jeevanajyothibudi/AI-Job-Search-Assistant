
import "./SystemNotification.css";

export default function SystemNotification({
  isArise = true,
  title,
  message,
  onClose,
}) {
  return (
    <div className="system-overlay">
      <div
        className={`system-notification ${
          isArise ? "system-arise" : "system-grandline"
        }`}
        role="dialog"
        aria-modal="true"
        aria-label={title}
      >
        <div className="system-heading">
          {isArise
            ? "ⓘ SYSTEM NOTIFICATION"
            : "⚓ CAPTAIN'S LOG"}
        </div>

        <div className="system-divider" />

        <div className="system-symbol">
          {isArise ? "⚔" : "☠"}
        </div>

        <h2>{title}</h2>

        <p>{message}</p>

        <button
          className="system-confirm"
          onClick={onClose}
        >
          {isArise ? "CONFIRM" : "SET SAIL"}
        </button>
      </div>
    </div>
  );
}
