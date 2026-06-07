'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/contexts/AuthContext';
import Navbar from '@/app/components/landing/Navbar';
import Hero from '@/app/components/landing/Hero';
import About from '@/app/components/landing/About';
import Features from '@/app/components/landing/Features';
import Announcements from '@/app/components/landing/Announcements';
import Tutorial from '@/app/components/landing/Tutorial';
import Changelog from '@/app/components/landing/Changelog';
import Community from '@/app/components/landing/Community';
import Footer from '@/app/components/landing/Footer';
import AuthModals from '@/app/components/landing/AuthModals';

type AuthMode = 'login' | 'register';

export default function Home() {
  const { user, isLoggedIn, login, register, logout, isLoading } = useAuth();
  const router = useRouter();
  const [authModalMode, setAuthModalMode] = useState<AuthMode>('login');
  const [showAuthModal, setShowAuthModal] = useState(false);

  const openLogin = () => {
    setAuthModalMode('login');
    setShowAuthModal(true);
  };

  const openRegister = () => {
    setAuthModalMode('register');
    setShowAuthModal(true);
  };

  const switchMode = (mode: AuthMode) => {
    setAuthModalMode(mode);
  };

  const handleAuthSuccess = () => {
    setShowAuthModal(false);
    router.push('/chat');
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-[#0f1419] flex items-center justify-center">
        <div className="w-8 h-8 border-2 border-[#478cbf] border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#0f1419]">
      <Navbar
        isLoggedIn={isLoggedIn}
        username={user?.username}
        onLogin={openLogin}
        onRegister={openRegister}
        onLogout={logout}
      />

      <main>
        <Hero isLoggedIn={isLoggedIn} onRegister={openRegister} />
        <About />
        <Features />
        <Announcements />
        <Tutorial />
        <Changelog />
        <Community />
      </main>

      <Footer />

      <AuthModals
        mode={authModalMode}
        isOpen={showAuthModal}
        onClose={() => setShowAuthModal(false)}
        onSwitchMode={switchMode}
        onSuccess={handleAuthSuccess}
        onLogin={login}
        onRegister={register}
      />
    </div>
  );
}
