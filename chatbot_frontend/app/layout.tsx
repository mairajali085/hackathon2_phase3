import './globals.css';
import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import { ThemeProvider } from '@/components/shared/ThemeProvider';
import AuthWrapper from '@/components/shared/AuthWrapper';
import ChatbotRootWrapper from '@/components/chat/ChatbotRootWrapper';

const inter = Inter({ subsets: ['latin'] });

export const metadata: Metadata = {
  title: 'Todo App',
  description: 'A premium todo application with beautiful UI/UX',
};

export default function RootLayout({
  children,
}:
  {
    children: React.ReactNode;
  }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className={inter.className}>
        <ThemeProvider
          attribute="class"
          defaultTheme="system"
          enableSystem
          disableTransitionOnChange
        >
          <AuthWrapper>
            {children}

            {/* 🔥 CHAT ICON MUST BE HERE - GUARANTEED VISIBILITY */}
            <ChatbotRootWrapper />
          </AuthWrapper>
        </ThemeProvider>
      </body>
    </html>
  );
}
