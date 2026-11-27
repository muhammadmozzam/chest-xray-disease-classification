import React, { useEffect, useRef } from 'react';
import { gsap } from 'gsap';
// import './TechnologiesPage.css';

function TechnologiesPage() {
    const techListRef = useRef(null);
    // GSAP: You can animate each technology item individually.

    useEffect(() => {
        if (techListRef.current) {
            gsap.from(Array.from(techListRef.current.children).flatMap(child => Array.from(child.children)), 
                {opacity: 0, scale: 0.8, stagger: 0.1, duration: 0.4, ease: 'back.out(0.5)'}
            );
        }
    }, []);

    const technologies = [
        { name: "Python", description: "Core backend language for model training and API development." },
        { name: "TensorFlow & Keras", description: "Deep learning frameworks for building and training neural networks." },
        { name: "Flask", description: "Python micro-framework for building the backend API." },
        { name: "React", description: "JavaScript library for building the user interface." },
        { name: "Vite", description: "Next-generation frontend tooling for fast development." },
        { name: "GSAP (GreenSock)", description: "Professional JavaScript animation library for rich UI interactions." },
        { name: "OpenCV", description: "Used for image processing tasks, including Grad-CAM visualization." },
        { name: "Pandas & NumPy", description: "For data manipulation and numerical operations." },
        { name: "Scikit-learn", description: "For machine learning utilities and metrics." }
    ];

    return (
        <div style={{padding: '20px', maxWidth: '800px', margin: 'auto'}}> {/* Add CSS Class */}
            <h2>Technologies Used</h2>
            <ul ref={techListRef} style={{listStyle: 'none', padding:0}}>
                {technologies.map(tech => (
                    <li key={tech.name} style={{background: '#2c2c44', margin: '10px 0', padding: '15px', borderRadius: '8px'}}> {/* Add CSS Class */}
                        <h3 style={{color: '#82aaff', marginTop: 0}}>{tech.name}</h3>
                        <p>{tech.description}</p>
                    </li>
                ))}
            </ul>
        </div>
    );
}
export default TechnologiesPage;