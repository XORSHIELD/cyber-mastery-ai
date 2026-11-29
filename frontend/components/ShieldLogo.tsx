/** XORSHIELD mark: inline SVG shield, no image asset. */
export default function ShieldLogo({ size = 32 }: { size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 32 32"
      role="img"
      aria-label="XORSHIELD logo"
    >
      <path
        d="M16 2 28 8v8c0 7.5-5.1 12.6-12 14C9.1 28.6 4 23.5 4 16V8l12-6Z"
        fill="none"
        stroke="currentColor"
        strokeWidth="2.4"
        strokeLinejoin="round"
      />
      <path
        d="M11 9v7a5 5 0 0 0 10 0V9"
        fill="none"
        stroke="currentColor"
        strokeWidth="2.4"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <path
        d="M11 20.5 16 24l5-3.5"
        fill="none"
        stroke="currentColor"
        strokeWidth="2.4"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}
