/** XORSHIELD mark: official brand logo. `size` is the height; width follows. */
import Image from "next/image";

const W = 1334;
const H = 931;

export default function ShieldLogo({ size = 32 }: { size?: number }) {
  return (
    <Image
      src="/logo.png"
      alt="XORSHIELD logo"
      width={Math.round((size * W) / H)}
      height={size}
      priority
    />
  );
}
