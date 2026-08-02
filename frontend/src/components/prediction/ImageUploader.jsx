import { AnimatePresence, motion } from 'framer-motion';
import { useEffect, useId, useRef, useState } from 'react';
import { HiArrowUpTray, HiInformationCircle, HiPhoto, HiTrash } from 'react-icons/hi2';

const acceptedTypes = ['image/jpeg', 'image/png', 'image/webp'];
const maxFileSize = 10 * 1024 * 1024;

function validateImage(file) {
  if (!acceptedTypes.includes(file.type)) {
    return 'Choose a JPEG, PNG, or WebP image.';
  }
  if (file.size > maxFileSize) {
    return 'Choose an image smaller than 10 MB.';
  }
  return null;
}

/** Accessible image selection interface for a single soil-surface photograph. */
function ImageUploader({ isPredicting = false, onCancel, onImageChange, onSubmit, requestError = '', uploadProgress = null }) {
  const inputId = useId();
  const inputRef = useRef(null);
  const [selectedImage, setSelectedImage] = useState(null);
  const [error, setError] = useState('');
  const [isDragging, setIsDragging] = useState(false);

  useEffect(() => () => {
    if (selectedImage) {
      URL.revokeObjectURL(selectedImage.previewUrl);
    }
  }, [selectedImage]);

  const chooseImage = (file) => {
    if (!file || isPredicting) return;

    const validationError = validateImage(file);
    if (validationError) {
      setError(validationError);
      return;
    }

    setError('');
    setSelectedImage({
      file,
      previewUrl: URL.createObjectURL(file),
    });
    onImageChange?.(file);
  };

  const handleInputChange = (event) => {
    chooseImage(event.target.files?.[0]);
    event.target.value = '';
  };

  const handleDrop = (event) => {
    event.preventDefault();
    setIsDragging(false);
    if (!isPredicting) chooseImage(event.dataTransfer.files?.[0]);
  };

  const removeImage = () => {
    setSelectedImage(null);
    setError('');
    onImageChange?.(null);
  };

  const openFileBrowser = () => {
    if (!isPredicting) inputRef.current?.click();
  };

  const handleDropzoneKeyDown = (event) => {
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault();
      openFileBrowser();
    }
  };

  return (
    <section aria-labelledby="upload-heading" className="glass-panel rounded-3xl p-5 sm:p-8">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <p className="section-kicker">Step 1 of 1</p>
          <h2 id="upload-heading" className="mt-2 text-2xl font-bold tracking-tight text-slate-900">Upload a soil image</h2>
          <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-600">Choose one clear, well-lit photograph of the soil surface to prepare it for analysis.</p>
        </div>
        <span className="inline-flex w-fit items-center gap-1.5 rounded-full border border-green-200 bg-green-50 px-3 py-1.5 text-xs font-semibold text-green-700">
          <HiInformationCircle className="size-4" aria-hidden="true" />
          Image only
        </span>
      </div>

      <input
        ref={inputRef}
        id={inputId}
        type="file"
        accept="image/jpeg,image/png,image/webp"
        className="sr-only"
        onChange={handleInputChange}
        disabled={isPredicting}
      />

      <AnimatePresence mode="wait">
        {selectedImage ? (
          <motion.div
            key="preview"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="mt-7 overflow-hidden rounded-2xl border border-green-100 bg-white shadow-sm"
          >
            <div className="grid sm:grid-cols-[minmax(11rem,15rem)_1fr]">
              <div className="aspect-[4/3] overflow-hidden bg-slate-100">
                <img src={selectedImage.previewUrl} alt={`Selected soil image: ${selectedImage.file.name}`} className="size-full object-cover" />
              </div>
              <div className="flex flex-col justify-between gap-5 p-5">
                <div>
                    <span className="inline-flex items-center gap-2 text-sm font-semibold text-green-700">
                    <HiPhoto className="size-5" aria-hidden="true" />
                    Image selected
                  </span>
                  <p className="mt-3 break-all text-sm font-medium text-white">{selectedImage.file.name}</p>
                  <p className="mt-1 text-sm text-slate-400">{(selectedImage.file.size / (1024 * 1024)).toFixed(2)} MB · {selectedImage.file.type.replace('image/', '').toUpperCase()}</p>
                </div>
                <div className="flex flex-wrap gap-3">
                  <button type="button" onClick={openFileBrowser} disabled={isPredicting} className="secondary-action disabled:cursor-not-allowed disabled:opacity-50">
                    Replace image
                  </button>
                  <button type="button" onClick={removeImage} disabled={isPredicting} className="secondary-action border-rose-300/20 text-rose-200 hover:border-rose-300/50 hover:bg-rose-300/10 disabled:cursor-not-allowed disabled:opacity-50">
                    <HiTrash className="size-4" aria-hidden="true" />
                    Remove image
                  </button>
                </div>
                <div className="flex flex-wrap items-center gap-3">
                  <button type="button" onClick={onSubmit} disabled={isPredicting} className="primary-action disabled:cursor-not-allowed">
                    {isPredicting ? 'Analysing image...' : 'Run prediction'}
                  </button>
                  {isPredicting && <button type="button" onClick={onCancel} className="secondary-action">Cancel</button>}
                </div>
                {isPredicting && uploadProgress !== null && (
                  <div className="space-y-2" role="status" aria-live="polite">
                    <div className="flex justify-between text-xs font-medium text-slate-400"><span>Uploading image</span><span>{uploadProgress}%</span></div>
                    <div className="h-2 overflow-hidden rounded-full bg-slate-800"><div className="h-full rounded-full bg-cyan-300 transition-all" style={{ width: `${uploadProgress}%` }} /></div>
                  </div>
                )}
              </div>
            </div>
          </motion.div>
        ) : (
          <motion.div
            key="dropzone"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            role="button"
            tabIndex={0}
            aria-label="Choose a soil image to upload"
            onKeyDown={handleDropzoneKeyDown}
            onClick={openFileBrowser}
            onDragEnter={(event) => {
              event.preventDefault();
              if (!isPredicting) setIsDragging(true);
            }}
            onDragOver={(event) => event.preventDefault()}
            onDragLeave={() => setIsDragging(false)}
            onDrop={handleDrop}
            aria-disabled={isPredicting}
            className={`group mt-7 flex min-h-72 cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed px-6 py-10 text-center outline-none transition duration-300 sm:min-h-80 ${
              isDragging
                ? 'border-green-500 bg-green-50'
                : 'border-green-200 bg-white hover:border-green-500 hover:bg-green-50/60 focus:border-green-500 focus:bg-green-50'
            }`}
          >
            <span className="grid size-20 place-items-center rounded-2xl border border-green-200 bg-gradient-to-br from-green-500 to-green-700 text-white shadow-sm transition-transform duration-300 group-hover:scale-105">
              <HiArrowUpTray className="size-9" aria-hidden="true" />
            </span>
            <h3 className="mt-6 text-xl font-semibold text-slate-900">Drop your soil image here</h3>
            <p className="mt-2 max-w-sm text-sm leading-6 text-slate-600">Or select one from your device. A clear overhead image with even lighting works best.</p>
            <button
              type="button"
              onClick={(event) => {
                event.stopPropagation();
                openFileBrowser();
              }}
              className="primary-action mt-6"
              disabled={isPredicting}
            >
              Browse images
            </button>
            <p className="mt-5 text-xs font-medium text-slate-500">JPEG, PNG, or WebP · Maximum file size 10 MB</p>
          </motion.div>
        )}
      </AnimatePresence>

      <AnimatePresence>
        {(error || requestError) && (
          <motion.p
            role="alert"
            initial={{ opacity: 0, y: -4 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -4 }}
            className="mt-4 rounded-xl border border-rose-300/20 bg-rose-300/10 px-4 py-3 text-sm font-medium text-rose-100"
          >
            {error || requestError}
          </motion.p>
        )}
      </AnimatePresence>
    </section>
  );
}

export default ImageUploader;
