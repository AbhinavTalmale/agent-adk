import type { DeploymentInfo } from "../types";
import { stopDeployment } from "../api";
import { useState } from "react";

interface DeploymentStatusProps {
  deployment: DeploymentInfo;
}

const STATUS_COLORS: Record<string, string> = {
  running: "#22c55e",
  pending: "#f59e0b",
  stopped: "#6b7280",
  failed: "#ef4444",
};

export function DeploymentStatus({ deployment }: DeploymentStatusProps) {
  const [status, setStatus] = useState(deployment.status);
  const [stopping, setStopping] = useState(false);

  const handleStop = async () => {
    setStopping(true);
    try {
      const result = await stopDeployment(deployment.id);
      setStatus(result.status);
    } catch (err) {
      console.error("Failed to stop deployment:", err);
    } finally {
      setStopping(false);
    }
  };

  return (
    <div style={styles.card}>
      <div style={styles.header}>
        <span style={styles.label}>Deployment</span>
        <span
          style={{
            ...styles.badge,
            background: STATUS_COLORS[status] || "#6b7280",
          }}
        >
          {status}
        </span>
      </div>
      <div style={styles.details}>
        <div>
          <strong>App:</strong> {deployment.app_type}
        </div>
        <div>
          <strong>Size:</strong> {deployment.template_size}
        </div>
        <div>
          <strong>Port:</strong>{" "}
          <a
            href={`http://localhost:${deployment.port}`}
            target="_blank"
            rel="noopener noreferrer"
          >
            localhost:{deployment.port}
          </a>
        </div>
        <div>
          <strong>Container:</strong> {deployment.container_name}
        </div>
      </div>
      {status === "running" && (
        <button onClick={handleStop} disabled={stopping} style={styles.stopBtn}>
          {stopping ? "Stopping..." : "Stop Deployment"}
        </button>
      )}
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  card: {
    marginTop: 8,
    padding: 12,
    border: "1px solid #e0e0e0",
    borderRadius: 8,
    background: "#f8fafc",
    fontSize: 13,
  },
  header: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: 8,
  },
  label: {
    fontWeight: 700,
    fontSize: 13,
  },
  badge: {
    padding: "2px 8px",
    borderRadius: 12,
    color: "#fff",
    fontSize: 11,
    fontWeight: 600,
  },
  details: {
    display: "flex",
    flexDirection: "column",
    gap: 4,
  },
  stopBtn: {
    marginTop: 8,
    padding: "6px 14px",
    fontSize: 12,
    border: "1px solid #ef4444",
    borderRadius: 6,
    background: "#fff",
    color: "#ef4444",
    cursor: "pointer",
    fontWeight: 600,
  },
};
