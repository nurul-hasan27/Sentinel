export default function Planned({ name }: { name: string }) {
  return (
    <div className="card" data-testid="planned-screen">
      <h1>{name}</h1>
      <span className="badge">PLANNED</span>
      <p>This screen is in the design canvas but not built yet. It arrives in a later phase; nothing here is simulated.</p>
    </div>
  );
}
