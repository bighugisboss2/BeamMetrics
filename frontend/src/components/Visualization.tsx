import { ResponsiveContainer, Treemap } from 'recharts'

export function TreeViz({ data }: { data: any }) {
  const flat = (node: any) => {
    const children = node.children || []
    return [{ name: node.name, size: 1 }, ...children.flatMap((c: any) => flat(c))]
  }

  const items = flat(data)

  return (
    <div className="h-80">
      <ResponsiveContainer>
        <Treemap
          data={items}
          dataKey="size"
          stroke="#222"
          fill="#f59e0b"
        />
      </ResponsiveContainer>
    </div>
  )
}

export function GraphViz({ data }: { data: any }) {
  return (
    <div className="space-y-2">
      <h3 className="font-medium text-brand-gold">Entities</h3>
      <ul className="list-disc pl-5 text-sm">
        {(data?.nodes || []).map((n: any) => (
          <li key={n.id}>
            <span className="text-white/90">{n.label}</span>
            <span className="text-brand-goldLight"> ({n.group})</span>
          </li>
        ))}
      </ul>
    </div>
  )
} 