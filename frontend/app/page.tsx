import TrackCard from "@/components/TrackCard";

export default function LandingPage() {
  return (
    <main>
      {/* Hero */}
      <section className="bg-gradient-to-br from-violet-700 via-purple-600 to-fuchsia-500 text-white py-24 px-6 text-center">
        <div className="max-w-3xl mx-auto">
          <span className="inline-block bg-white/20 text-white text-sm font-medium px-4 py-1 rounded-full mb-6">
            🇮🇳 Proudly India-focused
          </span>
          <h1 className="text-5xl font-extrabold mb-5 leading-tight">
            Connecting Talent with<br />India&apos;s Women Tech Leaders
          </h1>
          <p className="text-lg text-violet-100 mb-10 max-w-xl mx-auto">
            Discover inspiring Indian women in tech — as speakers for your events or mentors for your journey.
          </p>
          <div className="flex justify-center gap-4 flex-wrap">
            <a href="/speaker" className="bg-amber-400 hover:bg-amber-300 text-gray-900 font-semibold px-8 py-3 rounded-full transition-all shadow-lg">
              Find a Speaker
            </a>
            <a href="/mentor" className="bg-white/20 hover:bg-white/30 text-white font-semibold px-8 py-3 rounded-full border border-white/40 transition-all">
              Find a Mentor
            </a>
          </div>
        </div>
      </section>

      {/* Track Cards */}
      <section className="max-w-5xl mx-auto px-6 py-20">
        <h2 className="text-2xl font-bold text-center text-gray-800 mb-3">Choose Your Track</h2>
        <p className="text-center text-gray-500 mb-12">Powered by AI — find the right match in seconds</p>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          <TrackCard
            title="Speaker Track"
            description="Find Indian women tech leaders to speak at your event. Get AI-matched profiles with suggested topics and outreach messages."
            href="/speaker"
            icon="🎤"
          />
          <TrackCard
            title="Mentor Track"
            description="Find Indian women tech mentors to guide your learning journey. Get scored matches with personalized intro messages."
            href="/mentor"
            icon="🧭"
          />
        </div>
      </section>

      {/* How it works */}
      <section className="bg-white py-20 px-6">
        <div className="max-w-4xl mx-auto text-center">
          <h2 className="text-2xl font-bold text-gray-800 mb-12">How It Works</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-10">
            {[
              { step: "1", icon: "📋", title: "Fill the Form", desc: "Tell us about your event or learning goals" },
              { step: "2", icon: "🤖", title: "AI Scouts & Scores", desc: "Our pipeline searches and ranks the best matches" },
              { step: "3", icon: "✉️", title: "Reach Out", desc: "Get a personalized outreach message ready to send" },
            ].map(({ step, icon, title, desc }) => (
              <div key={step} className="flex flex-col items-center">
                <div className="w-14 h-14 rounded-full bg-violet-100 flex items-center justify-center text-2xl mb-4">{icon}</div>
                <h3 className="font-semibold text-gray-800 mb-2">{title}</h3>
                <p className="text-gray-500 text-sm">{desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>
    </main>
  );
}
