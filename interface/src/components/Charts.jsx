
import React from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, LineChart, Line, CartesianGrid } from "recharts";

const colors = {positive:"#39e7b5",neutral:"#a78bfa",negative:"#ff718b",unknown:"#94a3b8"};

export function Donut({ data, nameKey = "name", valueKey = "value" }) {
  return (
    <>
    <ResponsiveContainer width="100%" height={230}>
      <PieChart>
        <Pie isAnimationActive={false} data={data} dataKey={valueKey} nameKey={nameKey} innerRadius={72} outerRadius={105} paddingAngle={3}>
          {data.map((item, i) => <Cell key={i} fill={colors[item[nameKey]] || "#63d9ff"} stroke="none" />)}
        </Pie>
        <Tooltip contentStyle={{background:"#f8fafc",color:"#111827"}} itemStyle={{color:"#111827"}}/>
      </PieChart>
    </ResponsiveContainer>
    <div className="chartLegend">{data.map(d=><span key={d[nameKey]}><span style={{color:colors[d[nameKey]]}}>●</span> {d[nameKey]} · {d[valueKey]}</span>)}</div>
    </>
  );
}

export function Bars({ data, xKey = "name", valueKey = "value" }) {
  return (
    <ResponsiveContainer width="100%" height={290}>
      <BarChart data={data} layout="vertical" margin={{ left: 25, right: 20 }}>
        <XAxis type="number" allowDecimals={false} tick={{fill:"var(--muted)"}}/>
        <YAxis type="category" dataKey={xKey} width={150} tick={{fill:"var(--muted)",fontSize:12}}/>
        <Tooltip contentStyle={{background:"#f8fafc",color:"#111827"}} itemStyle={{color:"#111827"}}/>
        <Bar isAnimationActive={false} dataKey={valueKey} radius={[0, 12, 12, 0]} fill="#63d9ff"/>
      </BarChart>
    </ResponsiveContainer>
  );
}

export function EngagementLine({ rows }) {
  const data = rows.slice(0, 30).map((row, i) => ({ index: i + 1, engagement: (row.likes || 0) + (row.retweets || 0) + (row.replies || 0) + (row.quotes || 0) }));
  return (
    <ResponsiveContainer width="100%" height={270}>
      <LineChart data={data}>
        <CartesianGrid strokeDasharray="3 3" opacity={0.25}/>
        <XAxis dataKey="index" tick={{fill:"var(--muted)"}}/>
        <YAxis tick={{fill:"var(--muted)"}}/>
        <Tooltip/>
        <Line isAnimationActive={false} type="monotone" dataKey="engagement" stroke="#39e7b5" strokeWidth={3} dot={false}/>
      </LineChart>
    </ResponsiveContainer>
  );
}
