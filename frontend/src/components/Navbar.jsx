
import React, { useRef, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { gsap } from 'gsap';
// import './Navbar.css'; // Your styles for the navbar

function Navbar() {
    const navRef = useRef(null);
    const logoRef = useRef(null);
    const navLinksRef = useRef([]); // Array for individual link animations

    useEffect(() => {
        const tl = gsap.timeline();
        tl.fromTo(navRef.current, { y: -100, opacity: 0 }, { y: 0, opacity: 1, duration: 0.8, ease: 'power3.out' })
          .fromTo(logoRef.current, { scale: 0.5, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.5, ease: 'back.out(1.7)' }, "-=0.3")
          .fromTo(navLinksRef.current, 
            { opacity: 0, x: -20 }, 
            { opacity: 1, x: 0, duration: 0.4, stagger: 0.1, ease: 'power2.out' }, 
            "-=0.3"
          );
    }, []);

    const navItems = [
        { path: "/", label: "Home" },
        { path: "/detector", label: "Detector AI" },
        { path: "/about-project", label: "About Project" },
        { path: "/technologies", label: "Technologies" },
    ];

    return (
        <nav ref={navRef} style={styles.navbar}> {/* Inline styles for brevity, move to CSS */}
            <div ref={logoRef} style={styles.logo}>
                <Link to="/" style={styles.logoLink}>LungGuard AI</Link> {/* Example Project Name */}
            </div>
            <ul style={styles.navList}>
                {navItems.map((item, index) => (
                    <li key={item.label} ref={el => navLinksRef.current[index] = el} style={styles.navItem}>
                        <Link to={item.path} style={styles.navLink}>{item.label}</Link>
                    </li>
                ))}
            </ul>
        </nav>
    );
}

// Basic inline styles (move to Navbar.css for a real project)
const styles = {
    navbar: {
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        padding: '1rem 2rem',
        backgroundColor: '#2c2c44', // Darker shade
        color: 'white',
        boxShadow: '0 2px 10px rgba(0,0,0,0.2)',
        position: 'fixed', /* Or sticky */
        top: 0,
        left: 0,
        width: '100%',
        zIndex: 1000,
        boxSizing: 'border-box'
    },
    logo: { fontSize: '1.8em', fontWeight: 'bold' },
    logoLink: { color: '#82aaff', textDecoration: 'none' },
    navList: { listStyle: 'none', display: 'flex', margin: 0, padding: 0 },
    navItem: { marginLeft: '25px' },
    navLink: { color: 'white', textDecoration: 'none', fontSize: '1.1em', transition: 'color 0.3s ease' }
    // Add :hover styles for navLink in CSS
};

export default Navbar;