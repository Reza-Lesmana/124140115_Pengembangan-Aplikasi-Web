import styles from "./kartu.module.css";

export default function KartuMatkul({ kode, nama, sks }) {
  return (
    <article
      className={styles.kartu}
      style={{
        border: "1px solid #d1d5db",
        borderRadius: "8px",
        padding: "12px 16px",
        marginBottom: "10px",
      }}
    >
      <p style={{ fontSize: "0.85rem", color: "#6b7280", margin: 0 }}>{kode}</p>
      <h2 style={{ fontSize: "1.1rem", margin: "4px 0" }}>{nama}</h2>
      <p style={{ margin: 0, fontWeight: "600" }}>{sks} SKS</p>
    </article>
  );
}