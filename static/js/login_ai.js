document.addEventListener('DOMContentLoaded', () => {
    const robotHead = document.querySelector('.aibot-head');
    const container = document.querySelector('.aibot-container');
    const eyes = document.querySelectorAll('.eye');
    const inputs = document.querySelectorAll('input');

    if (!robotHead || !container) return;

    // Mouse Tracking
    document.addEventListener('mousemove', (e) => {
        const { clientX, clientY } = e;
        const { left, top, width, height } = container.getBoundingClientRect();

        // Calculate center of the robot
        const centerX = left + width / 2;
        const centerY = top + height / 2;

        // Calculate distance from center
        const deltaX = clientX - centerX;
        const deltaY = clientY - centerY;

        // Calculate rotation (limit to +/- 20 degrees)
        const rotateY = (deltaX / window.innerWidth) * 40;
        const rotateX = -(deltaY / window.innerHeight) * 40;

        robotHead.style.transform = `rotateX(${rotateX}deg) rotateY(${rotateY}deg)`;
    });

    // Input Focus Effects
    inputs.forEach(input => {
        input.addEventListener('focus', () => {
            robotHead.classList.add('focused');
            eyes.forEach(eye => eye.style.backgroundColor = '#ef4444'); // Red focus
        });

        input.addEventListener('blur', () => {
            robotHead.classList.remove('focused');
            eyes.forEach(eye => eye.style.backgroundColor = 'var(--accent-color)'); // Back to cyan
        });
    });
});
