import type { LucideIcon } from 'lucide-react';

interface Props {
  label: string;
  value: string | number;
  icon: LucideIcon;
  color?: string;
  bgColor?: string;
}

export default function StatCard({ label, value, icon: Icon, color = 'text-primary', bgColor = 'bg-primary-50' }: Props) {
  return (
    <div className="bg-white rounded-2xl p-5 shadow-sm hover:shadow-md transition-shadow duration-300 border border-slate-100">
      <div className="flex items-center justify-between mb-4">
        <span className="text-[13px] text-slate-500 font-medium">{label}</span>
        <div className={`w-10 h-10 rounded-xl ${bgColor} flex items-center justify-center`}>
          <Icon size={19} className={color} />
        </div>
      </div>
      <p className="text-3xl font-extrabold text-slate-900 tracking-tight">{value}</p>
    </div>
  );
}
