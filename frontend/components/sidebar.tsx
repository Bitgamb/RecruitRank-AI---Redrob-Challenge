"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  BarChart3,
  BriefcaseBusiness,
  FileText,
  Gauge,
  Home,
  ListChecks,
  Search,
  Trophy
} from "lucide-react";
import { cn } from "@/lib/utils";
import { ThemeToggle } from "@/components/theme-toggle";

const nav = [
  { href: "/", label: "Home", icon: Home },
  { href: "/dashboard", label: "Dashboard", icon: BarChart3 },
  { href: "/job-description", label: "Job Description", icon: FileText },
  { href: "/candidates", label: "Candidates", icon: Search },
  { href: "/ranking", label: "Ranking", icon: Trophy },
  { href: "/methodology", label: "Methodology", icon: Gauge },
  { href: "/submission", label: "Submission", icon: ListChecks }
];

export function Sidebar() {
  const pathname = usePathname();
  return (
    <aside className="sticky top-0 flex h-screen w-72 shrink-0 flex-col border-r border-border bg-card px-4 py-5 max-lg:hidden">
      <Link href="/" className="mb-8 flex items-center gap-3">
        <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary text-primary-foreground">
          <BriefcaseBusiness className="h-5 w-5" />
        </div>
        <div>
          <div className="font-semibold">RecruitRank AI</div>
          <div className="text-xs text-muted-foreground">Redrob challenge ranker</div>
        </div>
      </Link>
      <nav className="flex flex-1 flex-col gap-1">
        {nav.map((item) => {
          const Icon = item.icon;
          const active = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "flex h-10 items-center gap-3 rounded-lg px-3 text-sm text-muted-foreground transition",
                active ? "bg-primary/12 text-primary" : "hover:bg-muted hover:text-foreground"
              )}
            >
              <Icon className="h-4 w-4" />
              {item.label}
            </Link>
          );
        })}
      </nav>
      <ThemeToggle />
    </aside>
  );
}

export function MobileNav() {
  return (
    <div className="sticky top-0 z-30 flex items-center justify-between border-b border-border bg-card/95 px-4 py-3 backdrop-blur lg:hidden">
      <Link href="/" className="flex items-center gap-2 font-semibold">
        <BriefcaseBusiness className="h-5 w-5 text-primary" />
        RecruitRank AI
      </Link>
      <ThemeToggle />
    </div>
  );
}
