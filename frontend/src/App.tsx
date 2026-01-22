import { useState, useEffect } from 'react';

const useDebounce = <T,>(value: T, delay: number): T => {
  const [debouncedValue, setDebouncedValue] = useState<T>(value);
  useEffect(() => {
    const handler = setTimeout(() => setDebouncedValue(value), delay);
    return () => clearTimeout(handler);
  }, [value, delay]);
  return debouncedValue;
};

function App() {
  const [fgFile, setFgFile] = useState<File | null>(null);
  const [bgFile, setBgFile] = useState<File | null>(null);
  const [depthFile, setDepthFile] = useState<File | null>(null);

  const [angle, setAngle] = useState(45);
  const [elevation, setElevation] = useState(60);
  const [opacity, setOpacity] = useState(0.6);
  const [scale, setScale] = useState(0.5);

  const [result, setResult] = useState<{ composite: string, shadow: string, mask: string } | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const debouncedAngle = useDebounce(angle, 300);
  const debouncedElevation = useDebounce(elevation, 300);
  const debouncedOpacity = useDebounce(opacity, 300);
  const debouncedScale = useDebounce(scale, 300);

  const generate = async () => {
    if (!fgFile || !bgFile) return;

    setLoading(true);
    setError(null);

    const formData = new FormData();
    formData.append('foreground', fgFile);
    formData.append('background', bgFile);
    if (depthFile) formData.append('depth', depthFile);
    formData.append('angle', debouncedAngle.toString());
    formData.append('elevation', debouncedElevation.toString());
    formData.append('opacity', debouncedOpacity.toString());
    formData.append('scale', debouncedScale.toString());

    try {
      const response = await fetch('http://localhost:8000/generate_shadow', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`Server error: ${response.status}`);
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      console.error(err);
      setError(err instanceof Error ? err.message : 'Unknown error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (fgFile && bgFile) {
      generate();
    }
  }, [debouncedAngle, debouncedElevation, debouncedOpacity, debouncedScale, fgFile, bgFile, depthFile]);

  const handleFileChange = (setter: (f: File | null) => void) => (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setter(e.target.files[0]);
    }
  };

  return (
    <div className="min-h-screen flex flex-col md:flex-row bg-gray-950 text-gray-100 font-sans">
      <div className="w-full md:w-80 p-6 bg-gray-900 border-r border-gray-800 flex flex-col gap-6 overflow-y-auto z-10 shadow-xl">
        <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-400 to-indigo-400 bg-clip-text text-transparent">
          Shadow Gen
        </h1>

        <div className="space-y-4">
          <h2 className="text-sm font-semibold uppercase text-gray-500 tracking-wider">Assets</h2>

          <div className="space-y-2">
            <label className="block text-xs text-gray-400">Foreground (Cutout)</label>
            <input type="file" onChange={handleFileChange(setFgFile)} className="block w-full text-sm text-gray-400 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-xs file:font-semibold file:bg-blue-900 file:text-blue-300 hover:file:bg-blue-800 transition-colors cursor-pointer bg-gray-800 rounded-lg p-1" />
          </div>

          <div className="space-y-2">
            <label className="block text-xs text-gray-400">Background</label>
            <input type="file" onChange={handleFileChange(setBgFile)} className="block w-full text-sm text-gray-400 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-xs file:font-semibold file:bg-purple-900 file:text-purple-300 hover:file:bg-purple-800 transition-colors cursor-pointer bg-gray-800 rounded-lg p-1" />
          </div>

          <div className="space-y-2">
            <div className="flex justify-between items-center">
              <label className="block text-xs text-gray-400">Depth Map (Optional)</label>
              <span className="text-[10px] px-1.5 py-0.5 bg-yellow-900 text-yellow-200 rounded">BONUS</span>
            </div>
            <input type="file" onChange={handleFileChange(setDepthFile)} className="block w-full text-sm text-gray-400 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-xs file:font-semibold file:bg-yellow-900 file:text-yellow-300 hover:file:bg-yellow-800 transition-colors cursor-pointer bg-gray-800 rounded-lg p-1" />
          </div>
        </div>

        <div className="h-px bg-gray-800"></div>

        <div className="space-y-6">
          <h2 className="text-sm font-semibold uppercase text-gray-500 tracking-wider">Light Control</h2>

          <div className="space-y-2">
            <div className="flex justify-between">
              <label className="text-xs text-gray-400">Angle</label>
              <span className="text-xs font-mono text-blue-400">{angle}°</span>
            </div>
            <input
              type="range" min="0" max="360" value={angle}
              onChange={(e) => setAngle(Number(e.target.value))}
            />
            <div className="flex justify-between text-[10px] text-gray-600 px-1">
              <span>Right</span><span>Front</span><span>Left</span>
            </div>
          </div>

          <div className="space-y-2">
            <div className="flex justify-between">
              <label className="text-xs text-gray-400">Elevation</label>
              <span className="text-xs font-mono text-blue-400">{elevation}°</span>
            </div>
            <input
              type="range" min="1" max="89" value={elevation}
              onChange={(e) => setElevation(Number(e.target.value))}
            />
            <div className="flex justify-between text-[10px] text-gray-600 px-1">
              <span>Long</span><span>Short</span>
            </div>
          </div>

          <div className="space-y-2">
            <div className="flex justify-between">
              <label className="text-xs text-gray-400">Opacity</label>
              <span className="text-xs font-mono text-blue-400">{Math.round(opacity * 100)}%</span>
            </div>
            <input
              type="range" min="0" max="1" step="0.05" value={opacity}
              onChange={(e) => setOpacity(Number(e.target.value))}
            />
          </div>

          <div className="space-y-2">
            <div className="flex justify-between">
              <label className="text-xs text-gray-400">Subject Scale</label>
              <span className="text-xs font-mono text-blue-400">{Math.round(scale * 100)}%</span>
            </div>
            <input
              type="range" min="0.1" max="1.5" step="0.05" value={scale}
              onChange={(e) => setScale(Number(e.target.value))}
            />
            <div className="flex justify-between text-[10px] text-gray-600 px-1">
              <span>Tiny</span><span>Fit</span><span>Huge</span>
            </div>
          </div>
        </div>
      </div>

      <div className="flex-1 p-8 bg-black flex flex-col items-center justify-center relative overflow-hidden">
        <div className="absolute inset-0 opacity-20 pointer-events-none"
          style={{ backgroundImage: 'radial-gradient(#4a5568 1px, transparent 1px)', backgroundSize: '30px 30px' }}>
        </div>

        {error && (
          <div className="absolute top-4 bg-red-900/80 border border-red-500 text-red-200 px-4 py-2 rounded-lg backdrop-blur-sm z-50">
            {error}
          </div>
        )}

        {loading && (
          <div className="absolute inset-0 flex items-center justify-center bg-black/50 z-40 backdrop-blur-[2px]">
            <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500"></div>
          </div>
        )}

        <div className="flex flex-col gap-6 w-full max-w-5xl z-20">
          <div className="bg-gray-900 rounded-xl overflow-hidden shadow-2xl border border-gray-800 relative min-h-[400px] flex items-center justify-center">
            {result ? (
              <img src={`data:image/png;base64,${result.composite}`} alt="Composite" className="w-full h-auto object-contain max-h-[70vh]" />
            ) : (
              <div className="text-center text-gray-500">
                <p className="text-xl mb-2">👋 Ready to Start</p>
                <p className="text-sm">Upload a Foreground and Background to generate shadows.</p>
              </div>
            )}
          </div>

          {result && (
            <div className="grid grid-cols-2 gap-4">
              <div className="bg-gray-900 p-2 rounded-lg border border-gray-800">
                <p className="text-xs text-gray-500 mb-2 uppercase tracking-wide">Shadow Pass</p>
                <img src={`data:image/png;base64,${result.shadow}`} alt="Shadow" className="w-full h-32 object-contain bg-checkboard rounded" />
              </div>
              <div className="bg-gray-900 p-2 rounded-lg border border-gray-800">
                <p className="text-xs text-gray-500 mb-2 uppercase tracking-wide">Variable Blur Mask</p>
                <img src={`data:image/png;base64,${result.mask}`} alt="Mask" className="w-full h-32 object-contain bg-black rounded" />
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;
