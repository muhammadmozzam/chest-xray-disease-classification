import React, { useState, useEffect, useRef } from 'react';
import ImageUpload from '../components/ImageUpload'; // Adjust path if needed
import ResultsDisplay from '../components/ResultsDisplay'; // Adjust path if needed
import { gsap } from 'gsap';
// import './DetectorPage.css';

function DetectorPage() {
    const [predictionData, setPredictionData] = useState(null);
    const [isLoading, setIsLoading] = useState(false);
    const [errorMessage, setErrorMessage] = useState('');
    const pageRef = useRef(null);

    useEffect(() => {
        // GSAP: Animate the page content appearing
        if (pageRef.current) {
            gsap.fromTo(pageRef.current, {opacity: 0, y: 20}, {opacity: 1, y: 0, duration: 0.6, ease: 'power2.out'});
        }
    }, []);


    const handleNewPrediction = (data) => {
        setPredictionData(data);
    };

    return (
        <div ref={pageRef} className="detector-page-container" style={{padding: '20px'}}> {/* Add CSS class */}
            {/* GSAP: You can add an animated title here too */}
            <h2>AI Lung Disease Detector</h2>
            <p>Upload a chest X-Ray image to analyze for potential lung conditions.</p>
            
            <ImageUpload 
                onPrediction={handleNewPrediction} 
                setIsLoading={setIsLoading}
                setErrorMessage={setErrorMessage} 
            />

            {isLoading && <div className="loader"></div>} {/* Your styled loader */}
            {errorMessage && <p className="error-message">{errorMessage}</p>} {/* Your styled error */}
            
            {/* GSAP: The ResultsDisplay component itself has internal animations */}
            {predictionData && !isLoading && <ResultsDisplay data={predictionData} />}
        </div>
    );
}

export default DetectorPage;