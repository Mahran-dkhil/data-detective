import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './detective.css'
import DataDetective from './components/DataDetective'

createRoot(document.getElementById('detective-root')).render(
  <StrictMode>
    <DataDetective />
  </StrictMode>,
)