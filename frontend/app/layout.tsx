import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "LeadForward — India's Women Tech Leaders",
  description: "Connect talent with India's women tech leaders — find speakers and mentors",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="antialiased min-h-screen bg-violet-50">
        <nav className="bg-white border-b border-violet-100 shadow-sm">
          <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
            <a href="/" className="flex items-center gap-2">
              <span className="text-2xl">🌸</span>
              <span className="text-xl font-bold text-violet-700">LeadForward</span>
            </a>
            <div className="flex items-center gap-6 text-sm font-medium">
              <a href="/speaker" className="text-gray-600 hover:text-violet-700 transition-colors">Find Speakers</a>
              <a href="/mentor" className="text-gray-600 hover:text-violet-700 transition-colors">Find Mentors</a>
            </div>
          </div>
        </nav>
        {children}
        <footer className="mt-20 border-t border-violet-100 bg-white py-8 text-center text-sm text-gray-400">
          © 2025 LeadForward · Empowering India&apos;s women in tech
        </footer>
      </body>
    </html>
  );
}
