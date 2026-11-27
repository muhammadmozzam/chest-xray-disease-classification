import React, { useEffect, useRef } from 'react';
import { Link } from 'react-router-dom';
import { gsap } from 'gsap';
// import './HomePage.css';

function HomePage() {
    const heroRef = useRef(null);
    const titleRef = useRef(null);
    const subtitleRef = useRef(null);
    const ctaButtonRef = useRef(null);

    useEffect(() => {
        const tl = gsap.timeline({defaults: {duration: 0.8, ease: 'expo.out'}});
        // Example intro animation for the hero section
        if (heroRef.current) {
            tl.fromTo(heroRef.current, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.5 })
              .fromTo(titleRef.current, { y: 50, autoAlpha: 0 }, { y: 0, autoAlpha: 1 }, "-=0.2")
              .fromTo(subtitleRef.current, { y: 30, autoAlpha: 0 }, { y: 0, autoAlpha: 1 }, "-=0.5")
              .fromTo(ctaButtonRef.current, { scale: 0.5, autoAlpha: 0 }, { scale: 1, autoAlpha: 1, ease: 'back.out(1.7)' }, "-=0.4");
        }
    }, []);

    return (
        <div ref={heroRef} style={pageStyles.container} className="home-page"> {/* Add CSS classes */}
            <h1 ref={titleRef} style={pageStyles.title}>Hybrid Lung Infections Detection AI</h1>
            <p ref={subtitleRef} style={pageStyles.subtitle}>
                Leveraging Deep Learning and X-Ray imagery to provide insights into lung health.
            </p>
            {/* GSAP: Add more animated background elements, particle effects, etc. */}
            <div style={{marginTop: '30px'}}>
                <Link to="/detector" ref={ctaButtonRef} style={pageStyles.ctaButton}>
                    Try the Detector
                </Link>
            </div>
        </div>
    );
}

const pageStyles = { // Move to CSS
    container: { minHeight: '80vh', display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center', textAlign: 'center', padding: '20px' },
    title: { fontSize: '3em', marginBottom: '20px', color: '#82aaff'},
    subtitle: { fontSize: '1.4em', maxWidth: '700px', lineHeight: '1.6', color: '#c0c0e0' },
    ctaButton: { backgroundColor: '#4CAF50', color: 'white', padding: '15px 30px', borderRadius: '8px', textDecoration: 'none', fontSize: '1.2em', fontWeight: 'bold', transition: 'background-color 0.3s', display: 'inline-block' }
};

export default HomePage;