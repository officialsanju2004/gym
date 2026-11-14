import { site } from '../config/site';

/** Full-size logo artwork. Responsive: pass `sizes` to match the rendered width. */
export default function LogoImage({ className = '', sizes = '(min-width:1024px) 520px, 90vw', eager = false, style }) {
  return (
    <img
      src="/images/logo-960.png"
      srcSet="/images/logo-480.png 480w, /images/logo-960.png 960w"
      sizes={sizes}
      alt={`${site.brand} logo`}
      width="960"
      height="380"
      loading={eager ? 'eager' : 'lazy'}
      decoding="async"
      style={style}
      className={`h-auto w-full select-none ${className}`}
    />
  );
}
