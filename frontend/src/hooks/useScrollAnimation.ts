'use client';

import { useEffect, useRef, useState } from 'react';

/**
 * Intersection Observer hook for scroll-triggered animations.
 * Returns [ref, isVisible] — attach ref to the element you want to animate.
 */
export function useScrollAnimation<T extends HTMLElement = HTMLDivElement>(
  options?: IntersectionObserverInit & { once?: boolean }
) {
  const { once = true, ...observerOptions } = options || {};
  const ref = useRef<T>(null);
  const [isVisible, setIsVisible] = useState(false);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;

    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setIsVisible(true);
          if (once) observer.unobserve(el);
        } else if (!once) {
          setIsVisible(false);
        }
      },
      { threshold: 0.15, rootMargin: '0px 0px -40px 0px', ...observerOptions }
    );

    observer.observe(el);
    return () => observer.disconnect();
  }, [once, observerOptions.threshold, observerOptions.rootMargin]);

  return { ref, isVisible } as const;
}

/**
 * Staggered children animation — returns an array of booleans for each child.
 */
export function useStaggerAnimation(count: number, staggerMs = 80, baseDelayMs = 100) {
  const { ref, isVisible } = useScrollAnimation();
  const [visibleItems, setVisibleItems] = useState<boolean[]>(new Array(count).fill(false));

  useEffect(() => {
    if (!isVisible) return;
    const timers: ReturnType<typeof setTimeout>[] = [];
    for (let i = 0; i < count; i++) {
      timers.push(
        setTimeout(() => {
          setVisibleItems((prev) => {
            const next = [...prev];
            next[i] = true;
            return next;
          });
        }, baseDelayMs + i * staggerMs)
      );
    }
    return () => timers.forEach(clearTimeout);
  }, [isVisible, count, staggerMs, baseDelayMs]);

  return { ref, visibleItems, isVisible } as const;
}
