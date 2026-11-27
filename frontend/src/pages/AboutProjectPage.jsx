import React, { useEffect, useRef } from 'react';
import { gsap } from 'gsap';
// import './AboutProjectPage.css';

function AboutProjectPage() {
    const contentRef = useRef(null);
    // GSAP: Use refs for different text blocks, images, etc., to animate them in.

    useEffect(() => {
        if (contentRef.current) {
            gsap.from(contentRef.current.children, {opacity: 0, y: 20, stagger: 0.2, duration: 0.5, ease: 'power2.out'});
        }
    }, []);

    return (
        <div ref={contentRef} style={{padding: '20px', maxWidth: '800px', margin: 'auto'}}> {/* Add CSS Class */}
            <h2>About Our Project: Hybrid Lung Infections Detection</h2>
            <p>
                This Final Year Project, "Hybrid Lungs Infections Detection System using X-Ray Image in Deep Learning," 
                aims to develop an intelligent system capable of identifying multiple lung conditions such as Pneumonia, 
                Tuberculosis, COVID-19, and signs indicative of Lung Cancer and COPD from chest X-ray images.
            </p>
            <section>
                <h3>Problem Statement</h3>
                <p>
                    Early and accurate diagnosis of lung diseases is critical for effective treatment and patient outcomes. 
                    Manual interpretation of X-rays can be time-consuming, subjective, and challenging in resource-limited settings 
                    or areas with a shortage of expert radiologists. Our project seeks to address this by providing an 
                    AI-powered decision support tool.
                </p>
            </section>
            <section>
                <h3>Objectives</h3>
                <ul>
                    <li>Develop a robust deep learning model for multi-label lung disease classification.</li>
                    <li>Integrate various X-ray datasets to train the model.</li>
                    <li>Provide a user-friendly interface for image upload and result visualization.</li>
                    <li>Incorporate explainability features (like Grad-CAM) to highlight areas of interest in X-rays.</li>
                    <li>Achieve a stable and demonstrable prototype showcasing the potential of AI in medical imaging.</li>
                </ul>
            </section>
            {/* GSAP: Add more sections, images, and animate them with GSAP */}
        </div>
    );
}
export default AboutProjectPage;