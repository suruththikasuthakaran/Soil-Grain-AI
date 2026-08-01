import { MotionConfig } from 'framer-motion';
import AppRoutes from './routes/AppRoutes';

/** Application route entry point. */
function App() {
  return <MotionConfig reducedMotion="user"><AppRoutes /></MotionConfig>;
}

export default App;
