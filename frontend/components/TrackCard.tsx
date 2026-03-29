interface TrackCardProps {
  title: string;
  description: string;
  href: string;
  icon: string;
}

export default function TrackCard({ title, description, href, icon }: TrackCardProps) {
  return (
    <a
      href={href}
      className="group block rounded-2xl border border-violet-100 bg-white p-8 hover:border-violet-400 hover:shadow-xl transition-all duration-200"
    >
      <div className="w-14 h-14 rounded-xl bg-violet-100 group-hover:bg-violet-200 flex items-center justify-center text-3xl mb-5 transition-colors">
        {icon}
      </div>
      <h2 className="text-xl font-bold text-gray-800 mb-2">{title}</h2>
      <p className="text-gray-500 text-sm leading-relaxed mb-5">{description}</p>
      <span className="inline-flex items-center gap-1 text-violet-600 font-semibold text-sm group-hover:gap-2 transition-all">
        Get started <span>→</span>
      </span>
    </a>
  );
}
