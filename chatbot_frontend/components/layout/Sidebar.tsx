'use client';

import Link from 'next/link';
import { Home, Plus, Settings, Calendar, ListChecks } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { usePathname } from 'next/navigation';

export function Sidebar() {
  const pathname = usePathname();

  const navItems = [
    { href: '/dashboard', label: 'Home', icon: Home },
    { href: '/dashboard/tasks', label: 'My Tasks', icon: ListChecks },
    { href: '/dashboard/calendar', label: 'Calendar', icon: Calendar },
    { href: '/dashboard/settings', label: 'Settings', icon: Settings },
  ];

  return (
    <aside className="hidden md:block w-64 border-r p-4">
      <div className="space-y-4">
        <div className="flex items-center gap-2 px-2">
          <h2 className="text-lg font-bold">TodoApp</h2>
        </div>

        <nav className="space-y-1">
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <Link key={item.href} href={item.href as any}>
                <Button
                  variant={pathname === item.href ? 'secondary' : 'ghost'}
                  className={`w-full justify-start ${
                    pathname === item.href ? 'bg-accent' : ''
                  }`}
                >
                  <Icon className="mr-2 h-4 w-4" />
                  {item.label}
                </Button>
              </Link>
            );
          })}
        </nav>

        <div className="pt-4 mt-4 border-t">
          <Button className="w-full">
            <Plus className="mr-2 h-4 w-4" />
            Add Task
          </Button>
        </div>
      </div>
    </aside>
  );
}