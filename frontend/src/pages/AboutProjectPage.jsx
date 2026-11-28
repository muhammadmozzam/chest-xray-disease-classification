import React, { useEffect, useRef } from 'react';
import { gsap } from 'gsap';

function AboutProjectPage() {
    const contentRef = useRef(null);

    useEffect(() => {
        if (contentRef.current) {
            gsap.from(contentRef.current.children, {opacity: 0, y: 20, stagger: 0.2, duration: 0.5, ease: 'power2.out'});
        }
    }, []);

    return (
        <div ref={contentRef} style={{padding: '20px', maxWidth: '800px', margin: 'auto'}}>
            <h2>About this project: Chest X-ray finding detection</h2>
            <p>
                This app flags 14 common findings on frontal chest X-rays (for example effusion, cardiomegaly,
                pneumothorax and pneumonia) and shows a Grad-CAM heatmap of where the model looked.
                It is a research prototype for learning, not a medical device, and must not be used for diagnosis.
            </p>
            <section>
                <h3>The model</h3>
                <p>
                    A DenseNet121 network, pretrained on ImageNet and fine-tuned on the NIH ChestX-ray14 dataset
                    (112,120 X-rays from 30,805 patients). Training and testing use the official patient-level split,
                    so no patient appears in both. On 25,596 test X-rays from 2,797 unseen patients it reaches a mean
                    AUC of 0.80 across the 14 findings.
                </p>
            </section>
            <section>
                <h3>Project history</h3>
                <ul>
                    <li>2025: first version with a small Keras CNN trained on several mixed datasets. When re-tested in 2026 it scored below chance (AUC 0.43).</li>
                    <li>2026: retrained from scratch with a single dataset, a patient-level split and DenseNet121.</li>
                    <li>Tuberculosis and COVID-19, which the 2025 version tried to detect, are not part of the current model.</li>
                </ul>
            </section>
            <section>
                <h3>Limitations</h3>
                <ul>
                    <li>NIH labels were extracted automatically from radiology reports and contain errors.</li>
                    <li>All images come from one hospital system; accuracy on other hospitals has not been tested yet.</li>
                    <li>A heatmap shows where the model looked, not proof that it reasoned correctly.</li>
                </ul>
            </section>
        </div>
    );
}
export default AboutProjectPage;
