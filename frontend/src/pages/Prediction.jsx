import { useCallback, useEffect, useRef, useState } from 'react';
import GrainSizeChart from '@/components/charts/GrainSizeChart';
import ImageUploader from '@/components/prediction/ImageUploader';
import PredictionResult from '@/components/prediction/PredictionResult';
import apiClient from '@/services/apiClient';

/** Image-selection workspace for Soil Grain AI predictions. */
function Prediction() {
  const abortControllerRef = useRef(null);
  const [prediction, setPrediction] = useState(null);
  const [isPredicting, setIsPredicting] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(null);
  const [requestError, setRequestError] = useState('');
  const [selectedFile, setSelectedFile] = useState(null);

  const cancelPrediction = useCallback(() => {
    abortControllerRef.current?.abort();
  }, []);

  useEffect(() => () => {
    abortControllerRef.current?.abort();
  }, []);

  const handleImageChange = useCallback((file) => {
    setSelectedFile(file);
    setPrediction(null);
    setRequestError('');
    setUploadProgress(null);
  }, []);

  const submitPrediction = useCallback(async () => {
    if (!selectedFile || isPredicting) return;

    const controller = new AbortController();
    abortControllerRef.current = controller;
    const formData = new FormData();
    formData.append('image', selectedFile);

    setIsPredicting(true);
    setUploadProgress(0);
    setRequestError('');
    setPrediction(null);

    try {
      const response = await apiClient.post('/predict', formData, {
        signal: controller.signal,
        headers: { 'Content-Type': 'multipart/form-data' },
        onUploadProgress: (event) => {
          if (event.total) {
            setUploadProgress(Math.round((event.loaded / event.total) * 100));
          }
        },
      });
      setPrediction(response.data);
      setUploadProgress(100);
    } catch (error) {
      if (error.code === 'ERR_CANCELED') {
        setRequestError('Prediction cancelled. You can try again when ready.');
      } else if (error.code === 'ECONNABORTED') {
        setRequestError('The prediction request timed out. Please try again.');
      } else if (error.response) {
        const message = error.response.data?.message || error.response.data?.detail;
        setRequestError(message || `The server could not complete the prediction (${error.response.status}).`);
      } else {
        setRequestError('Unable to reach the prediction service. Check your connection and try again.');
      }
    } finally {
      if (abortControllerRef.current === controller) {
        abortControllerRef.current = null;
        setIsPredicting(false);
      }
    }
  }, [isPredicting, selectedFile]);

  return (
    <div className="mx-auto max-w-6xl pb-6">
      <section className="glass-panel relative mb-8 overflow-hidden rounded-3xl px-6 py-10 sm:px-10 sm:py-12">
        <div className="absolute -right-20 -top-20 size-64 rounded-full bg-teal-300/10 blur-3xl" />
        <p className="section-kicker relative">Prediction workspace</p>
        <h1 className="relative mt-3 text-3xl font-bold tracking-tight text-white sm:text-5xl">Analyse a soil surface image</h1>
        <p className="relative mt-4 max-w-2xl leading-7 text-slate-300">Upload one representative photograph and receive a clear, exportable grain-size distribution in seconds.</p>
      </section>

      <ImageUploader
        isPredicting={isPredicting}
        onCancel={cancelPrediction}
        onImageChange={handleImageChange}
        onSubmit={submitPrediction}
        requestError={requestError}
        uploadProgress={uploadProgress}
      />

      <div className="sr-only" aria-live="polite">
        {isPredicting ? 'Prediction in progress.' : prediction ? 'Prediction complete.' : 'Prediction output areas are ready for the next analysis stage.'}
      </div>
      <PredictionResult prediction={prediction} />
      <GrainSizeChart prediction={prediction} />
    </div>
  );
}

export default Prediction;
