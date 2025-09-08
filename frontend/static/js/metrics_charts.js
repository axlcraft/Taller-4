// Script para mostrar las gráficas de métricas de salud

// Los datos llegan desde el backend y se guardan en una variable global
const metricsData = window.metricsData || [];

// Extraigo los datos necesarios para cada gráfica
const dates = metricsData.map(m => new Date(m.created_at).toLocaleDateString());
const systolicData = metricsData.map(m => m.systolic_pressure);
const diastolicData = metricsData.map(m => m.diastolic_pressure);
const heartRateData = metricsData.map(m => m.heart_rate);
const weightData = metricsData.map(m => m.weight);

// Opciones generales para que todas las gráficas tengan el mismo estilo
const commonOptions = {
    responsive: true,
    plugins: {
        legend: {
            labels: {
                color: 'white'
            }
        }
    },
    scales: {
        x: {
            ticks: {
                color: 'white'
            },
            grid: {
                color: 'rgba(255, 255, 255, 0.1)'
            }
        },
        y: {
            ticks: {
                color: 'white'
            },
            grid: {
                color: 'rgba(255, 255, 255, 0.1)'
            }
        }
    }
};

// Dibuja la gráfica de presión arterial (sistólica y diastólica)
const pressureCtx = document.getElementById('pressureChart').getContext('2d');
new Chart(pressureCtx, {
    type: 'line',
    data: {
        labels: dates,
        datasets: [{
            label: 'Presión Sistólica',
            data: systolicData,
            borderColor: '#ff6b6b',
            backgroundColor: 'rgba(255, 107, 107, 0.1)',
            tension: 0.4
        }, {
            label: 'Presión Diastólica',
            data: diastolicData,
            borderColor: '#4ecdc4',
            backgroundColor: 'rgba(78, 205, 196, 0.1)',
            tension: 0.4
        }]
    },
    options: {
        ...commonOptions,
        plugins: {
            ...commonOptions.plugins,
            title: {
                display: true,
                text: 'Presión Arterial (mmHg)',
                color: 'white',
                font: { size: 16 }
            }
        }
    }
});

// Dibuja la gráfica de frecuencia cardíaca
const heartRateCtx = document.getElementById('heartRateChart').getContext('2d');
new Chart(heartRateCtx, {
    type: 'line',
    data: {
        labels: dates,
        datasets: [{
            label: 'Frecuencia Cardíaca (lpm)',
            data: heartRateData,
            borderColor: '#45b7d1',
            backgroundColor: 'rgba(69, 183, 209, 0.1)',
            tension: 0.4
        }]
    },
    options: {
        ...commonOptions,
        plugins: {
            ...commonOptions.plugins,
            title: {
                display: true,
                text: 'Frecuencia Cardíaca (lpm)',
                color: 'white',
                font: { size: 16 }
            }
        }
    }
});

// Dibuja la gráfica de peso
const weightCtx = document.getElementById('weightChart').getContext('2d');
new Chart(weightCtx, {
    type: 'line',
    data: {
        labels: dates,
        datasets: [{
            label: 'Peso (kg)',
            data: weightData,
            borderColor: '#f9ca24',
            backgroundColor: 'rgba(249, 202, 36, 0.1)',
            tension: 0.4
        }]
    },
    options: {
        ...commonOptions,
        plugins: {
            ...commonOptions.plugins,
            title: {
                display: true,
                text: 'Peso (kg)',
                color: 'white',
                font: { size: 16 }
            }
        }
    }
});
