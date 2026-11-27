import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import { gsap } from 'gsap';
// import './ImageUpload.css'; // Your styles

function ImageUpload({ onPrediction, setIsLoading, setErrorMessage }) {
    const [selectedFile, setSelectedFile] = useState(null);
    const [previewUrl, setPreviewUrl] = useState(null);
    const fileInputRef = useRef(null);
    const uploadContainerRef = useRef(null);
    const uploadButtonRef = useRef(null);
    const analyzeButtonRef = useRef(null);
    const fileNameRef = useRef(null);

    useEffect(() => {
        // Initial animation for the component
        if (uploadContainerRef.current) {
            gsap.from(uploadContainerRef.current, { opacity: 0, y: 50, duration: 0.7, ease: 'power3.out' });
        }
    }, []);

    const handleFileChange = (event) => {
        const file = event.target.files[0];
        if (file) {
            setSelectedFile(file);
            setPreviewUrl(URL.createObjectURL(file));
            if (fileNameRef.current) {
                gsap.fromTo(fileNameRef.current, { opacity: 0, y: 10 }, { textContent: file.name, opacity: 1, y: 0, duration: 0.5 });
            }
        } else {
            setSelectedFile(null);
            setPreviewUrl(null);
            if (fileNameRef.current) {
                gsap.to(fileNameRef.current, { opacity: 0, y: 10, duration: 0.3, onComplete: () => fileNameRef.current.textContent = "No file chosen" });
                gsap.to(fileNameRef.current, { opacity: 1, y: 0, duration: 0.3, delay: 0.3});
            }
        }
    };

    const handleSubmit = async (event) => {
        event.preventDefault();
        if (!selectedFile) {
            setErrorMessage('Please select an image file first.');
            // GSAP: Animate error message
            return;
        }
        setIsLoading(true);
        onPrediction(null);
        setErrorMessage('');

        // GSAP: Animate button to show processing, e.g., disable and show spinner
        gsap.to(analyzeButtonRef.current, { opacity: 0.5, pointerEvents: 'none', duration: 0.2 });

        const formData = new FormData();
        formData.append('file', selectedFile);

        try {
            const response = await axios.post('http://127.0.0.1:5000/predict', formData, {
                headers: { 'Content-Type': 'multipart/form-data' },
            });
            onPrediction(response.data);
        } catch (error) {
            console.error("Error uploading image:", error);
            setErrorMessage(error.response?.data?.error || "Network error or server down.");
            onPrediction(null);
        } finally {
            setIsLoading(false);
            // GSAP: Restore button state
            gsap.to(analyzeButtonRef.current, { opacity: 1, pointerEvents: 'auto', duration: 0.2 });
        }
    };

    // Example hover animation for upload button
    const onButtonHover = (ref) => gsap.to(ref.current, { scale: 1.05, duration: 0.2 });
    const onButtonLeave = (ref) => gsap.to(ref.current, { scale: 1, duration: 0.2 });


    return (
        <div ref={uploadContainerRef} className="upload-section"> {/* Add CSS class */}
            <form onSubmit={handleSubmit}>
                <input type="file" ref={fileInputRef} onChange={handleFileChange} style={{ display: 'none' }} accept="image/png, image/jpeg, image/jpg" />
                <button 
                    type="button" 
                    ref={uploadButtonRef}
                    onClick={() => fileInputRef.current.click()}
                    onMouseEnter={() => onButtonHover(uploadButtonRef)}
                    onMouseLeave={() => onButtonLeave(uploadButtonRef)}
                    className="upload-button-style" /* Add CSS class */
                >
                    Choose X-Ray Image
                </button>
                <div ref={fileNameRef} className="file-name-display">No file chosen</div> {/* Add CSS class */}
                {previewUrl && (
                    <div className="image-preview-container"> {/* Add CSS class */}
                        <img src={previewUrl} alt="Preview" className="image-preview-style" /> {/* Add CSS class */}
                    </div>
                )}
                <button 
                    type="submit" 
                    ref={analyzeButtonRef}
                    disabled={!selectedFile || isLoading} 
                    onMouseEnter={() => onButtonHover(analyzeButtonRef)}
                    onMouseLeave={() => onButtonLeave(analyzeButtonRef)}
                    className="analyze-button-style" /* Add CSS class */
                >
                    {isLoading ? "Analyzing..." : "Analyze Image"}
                </button>
            </form>
        </div>
    );
}
export default ImageUpload;