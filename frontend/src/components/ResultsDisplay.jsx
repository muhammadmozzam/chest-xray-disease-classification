import React, { useEffect, useRef } from 'react';
import { gsap } from 'gsap';
// import './ResultsDisplay.css'; // Your styles

const API_BASE_URL = 'http://127.0.0.1:5000';

function ResultsDisplay({ data }) {
    const containerRef = useRef(null);
    const titleRef = useRef(null);
    const predictionTextRef = useRef(null);
    const probabilityRefs = useRef([]);
    const originalImageRef = useRef(null);
    const gradCamImageRef = useRef(null);

    useEffect(() => {
        if (data && !data.error && containerRef.current) {
            const tl = gsap.timeline({ defaults: { ease: "power3.out" } });
            // Animate container
            tl.fromTo(containerRef.current, { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.6 });
            
            // Animate title
            if(titleRef.current) tl.fromTo(titleRef.current, { opacity: 0, scale: 0.9 }, { opacity: 1, scale: 1, duration: 0.5 }, "-=0.3");
            
            // Animate prediction text
            if(predictionTextRef.current) tl.fromTo(predictionTextRef.current, { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: 0.5 });
            
            // Animate probability items
            probabilityRefs.current.forEach((el, index) => {
                if (el) {
                    tl.fromTo(el, { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: 0.3, ease: "power2.out" }, `-=${0.5 - (index * 0.05)}`); // Staggered effect
                }
            });

            // Animate images
            if (originalImageRef.current) tl.fromTo(originalImageRef.current, { opacity: 0, filter:"blur(5px)" }, { opacity: 1, filter:"blur(0px)", duration: 0.7 });
            if (gradCamImageRef.current && data.grad_cam_image_url) {
                tl.fromTo(gradCamImageRef.current, { opacity: 0, filter:"blur(5px)" }, { opacity: 1, filter:"blur(0px)", duration: 0.7 }, "-=0.4");
            }
        } else if (data && data.error && containerRef.current) {
            gsap.fromTo(containerRef.current, { opacity: 0 }, { opacity: 1, duration: 0.5 });
        }
    }, [data]);

    if (!data) return null;

    return (
        <div ref={containerRef} className="results-section"> {/* Add CSS class */}
            {data.error ? (
                <p className="error-message">Server Error: {data.error}</p>
            ) : (
                <>
                    <h2 ref={titleRef}>Analysis Results</h2>
                    <p ref={predictionTextRef} className="prediction-summary"> {/* Add CSS class */}
                        <strong>Detected:</strong> {data.predictions_text || 'None above threshold'}
                    </p>

                    <div className="images-comparison"> {/* Add CSS class */}
                        <div className="image-container">  {/* Add CSS class */}
                            <h3>Original Image</h3>
                            {/* You'll need to get the original image preview here if not already shown */}
                            {/* For now, assuming ImageUpload component shows it. If not, pass original file data here */}
                            {/* <img ref={originalImageRef} src={URL_OF_ORIGINAL_UPLOADED_IMAGE_PREVIEW} alt="Original X-Ray" /> */}
                        </div>
                        {data.grad_cam_image_url && (
                            <div ref={gradCamImageRef} className="image-container"> {/* Add CSS class */}
                                <h3>Model Focus (Grad-CAM)</h3>
                                <img src={`${API_BASE_URL}${data.grad_cam_image_url}`} alt="Grad-CAM Heatmap" />
                            </div>
                        )}
                    </div>

                    <div className="probabilities-details"> {/* Add CSS class */}
                        <h3>Detailed Probabilities:</h3>
                        <ul>
                            {data.probabilities && Object.entries(data.probabilities).map(([disease, prob], index) => (
                                <li key={disease} ref={el => probabilityRefs.current[index] = el}>
                                    {disease}: {prob}
                                </li>
                            ))}
                        </ul>
                    </div>
                </>
            )}
        </div>
    );
}
export default ResultsDisplay;