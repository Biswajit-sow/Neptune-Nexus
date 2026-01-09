'use client';
import { useState } from 'react';

const FEATURE_NAMES = [
  "duration", "src_bytes", "dst_bytes", "land", "wrong_fragment", "urgent",
  "hot", "num_failed_logins", "logged_in", "num_compromised", "root_shell",
  "su_attempted", "num_root", "num_file_creations", "num_shells",
  "num_access_files", "num_outbound_cmds", "is_host_login", "is_guest_login",
  "count", "srv_count", "serror_rate", "srv_serror_rate", "rerror_rate",
  "srv_rerror_rate", "same_srv_rate", "diff_srv_rate", "srv_diff_host_rate",
  "dst_host_count", "dst_host_srv_count", "dst_host_same_srv_rate",
  "dst_host_diff_srv_rate", "dst_host_same_src_port_rate",
  "dst_host_srv_diff_host_rate", "dst_host_serror_rate",
  "dst_host_srv_serror_rate", "dst_host_rerror_rate",
  "dst_host_srv_rerror_rate", "protocol_type_icmp", "protocol_type_tcp",
  "protocol_type_udp", "service_dhcp", "service_dns", "service_ftp",
  "service_gopher", "service_http", "service_https", "service_imap",
  "service_ntp", "service_other", "service_pop3", "service_private",
  "service_smtp", "service_snmp", "service_ssh", "service_telnet",
  "flag_RSTO", "flag_RSTOS0", "flag_RSTR", "flag_S0", "flag_S1", "flag_S2",
  "flag_S3", "flag_SF", "flag_SH"
];

export default function AnomalyForm() {
  const [formData, setFormData] = useState(
    Object.fromEntries(FEATURE_NAMES.map(n => [n, 0.5]))
  );
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');

  const handleChange = (name, value) => {
    setFormData(prev => ({
      ...prev,
      [name]: value === '' ? '' : Number(value)
    }));
  };

  const handleSubmit = async () => {
    setLoading(true);
    setErrorMsg('');
    setResult(null);
    try {
      // 1) Build array in EXACT order expected by backend
      const features = FEATURE_NAMES.map(name => Number(formData[name]) || 0);

      const res = await fetch('http://127.0.0.1:5000/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ features })
      });

      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.message || err.error || 'Backend error');
      }

      const data = await res.json();
      setResult({
        raw_score: data.raw_score,
        anomaly_score: data.anomaly_score,
        is_anomaly: data.is_anomaly,
        confidence: Math.abs(data.anomaly_score) * 100
      });
    } catch (err) {
      setErrorMsg(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-900 text-slate-100 p-6">
      <h1 className="text-2xl font-bold text-cyan-400 mb-4">
        NetGuard ML – Manual Feature Input
      </h1>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 max-h-[60vh] overflow-y-auto mb-4">
        {FEATURE_NAMES.map((name, idx) => (
          <div key={name} className="flex flex-col text-xs">
            <label className="mb-1 font-semibold text-slate-300">
              {idx}. {name}
            </label>
            <input
              type="number"
              step="0.01"
              value={formData[name]}
              onChange={e => handleChange(name, e.target.value)}
              className="bg-slate-800 border border-slate-600 rounded px-2 py-1 text-xs focus:outline-none focus:border-cyan-400"
            />
          </div>
        ))}
      </div>

      <button
        onClick={handleSubmit}
        disabled={loading}
        className="bg-cyan-500 hover:bg-cyan-600 disabled:bg-slate-600 text-white font-semibold px-4 py-2 rounded mb-4"
      >
        {loading ? 'Sending…' : 'Send to Backend'}
      </button>

      {errorMsg && (
        <div className="mb-3 text-sm text-red-400">
          Error: {errorMsg}
        </div>
      )}

      {result && (
        <div className="bg-slate-800 border border-cyan-500 rounded p-4 text-sm space-y-2">
          <p><span className="font-semibold">Raw score:</span> {result.raw_score}</p>
          <p><span className="font-semibold">Anomaly score:</span> {result.anomaly_score}</p>
          <p>
            <span className="font-semibold">Classification:</span>{' '}
            {result.is_anomaly === 1 ? 'ANOMALY' : 'NORMAL'}
          </p>
          <p><span className="font-semibold">Confidence:</span> {result.confidence.toFixed(1)}%</p>
        </div>
      )}
    </div>
  );
}
