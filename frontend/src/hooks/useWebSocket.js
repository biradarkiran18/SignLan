export function useWebSocket(sessionId) {
  const [prediction, setPrediction] = React.useState(null)
  const [status, setStatus] = React.useState('idle') // idle|connecting|open|error
  const wsRef = React.useRef(null)

  const connect = React.useCallback(() => {
    const token = localStorage.getItem('access_token')
    const wsBase = import.meta.env.VITE_WS_URL || 'ws://localhost:8000'
    const url = `${wsBase}/api/v1/ws/interpret/${sessionId}?token=${token}`
    
    wsRef.current = new WebSocket(url)
    wsRef.current.onopen = () => setStatus('open')
    wsRef.current.onclose = () => setStatus('idle')
    wsRef.current.onerror = () => setStatus('error')
    wsRef.current.onmessage = (e) => {
      const msg = JSON.parse(e.data)
      if (msg.type === 'prediction') setPrediction(msg)
    }
    setStatus('connecting')
  }, [sessionId])

  const sendLandmarks = React.useCallback((landmarks) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({
        type: 'landmarks',
        session_id: sessionId,
        ts: Date.now() / 1000,
        landmarks,
      }))
    }
  }, [sessionId])

  const disconnect = React.useCallback(() => {
    wsRef.current?.close()
  }, [])

  return { prediction, status, connect, sendLandmarks, disconnect }
}
