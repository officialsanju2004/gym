import { site } from '../config/site';

/** Compact logo for the navbar. The artwork already contains the brand name, so no extra text is shown. */
export default function Logo({ className = '', size = 'h-15 sm:h-20' }) {
  return (
    <span className={`inline-flex items-center ${className}`}>
      <img
        src="/images/logo-480.png"
        srcSet="/images/logo-480.png 480w, /images/logo-960.png 960w"
        sizes="140px"
        alt={`${site.brand} logo`}
        width="480"
        height="190"
        className={`${size} w-auto select-none`}
      />
    </span>
  );
}
