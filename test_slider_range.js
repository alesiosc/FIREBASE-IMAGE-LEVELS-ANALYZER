// Test to verify the slider range is correctly set to 1-30
const testSliderRange = () => {
  const slider = document.getElementById('threshold-slider');
  if (slider) {
    console.log('Slider min:', slider.min);
    console.log('Slider max:', slider.max);
    console.log('Slider value:', slider.value);
    
    // Verify the range is 1-30
    if (slider.min === '1' && slider.max === '30') {
      console.log('✅ Slider range is correctly set to 1-30');
    } else {
      console.log('❌ Slider range is incorrect');
    }
  } else {
    console.log('Slider not found');
  }
};

// Run the test
testSliderRange();