'use client';

import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { AuthUser, isAuthenticated, getUser, fetchMe, refreshAuth, saveAuth, clearAuth, login as authLogin, register as authRegister, logout as authLogout } from '@/lib/auth';

interface AuthContextType {
  user: AuthUser | null;
  isLoading: boolean;
  isLoggedIn: boolean;
  login: (username: string, password: string) => Promise<void>;
  register: (username: string, password: string, email: string, inviteCode: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType>({
  user: null,
  isLoading: true,
  isLoggedIn: false,
  login: async () => {},
  register: async () => {},
  logout: () => {},
});

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const init = async () => {
      if (isAuthenticated()) {
        // 尝试刷新token
        await refreshAuth();
        // 获取用户信息
        const userInfo = await fetchMe();
        if (userInfo) {
          setUser(userInfo);
        } else {
          // Token无效，彻底清除认证状态
          clearAuth();
          setUser(null);
        }
      }
      setIsLoading(false);
    };

    init();
  }, []);

  const login = useCallback(async (username: string, password: string) => {
    const data = await authLogin(username, password);
    setUser(data.user);
  }, []);

  const register = useCallback(async (username: string, password: string, email: string, inviteCode: string) => {
    const data = await authRegister(username, password, email, inviteCode);
    setUser(data.user);
  }, []);

  const logout = useCallback(() => {
    setUser(null);
    authLogout();
  }, []);

  return (
    <AuthContext.Provider
      value={{
        user,
        isLoading,
        isLoggedIn: !!user,
        login,
        register,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
