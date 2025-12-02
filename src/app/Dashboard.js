import React, { useState, useEffect } from 'react';
import VideoPlayer from '../components/VideoPlayer';

// Daftar CCTV
const cctvStreams = [
  { id: 'cctv1', title: 'Area Tugu Tunas' },
  { id: 'cctv3', title: 'Jl. Srigunting 1' },
  { id: 'cctv4', title: 'Simpang Gajahmada Tentrem Mall' },
  { id: 'cctv2', title: 'Jl. Srigunting 2' },
  // CCTV Eksternal Baru
  { 
    id: 'cctv5', 
    title: 'Pantau Pekalongan', 
    externalUrl: 'https://rtsp.pekalongankota.go.id/stream/723919ec-c0ae-43a9-90f8-a513d5823b27/channel/1/hls/live/index.m3u8' 
  },
  {
    id: 'cctv6',
    title: 'AQILA',
    externalUrl: 'https://rtvstream.rtv.co.id:4555/hls/rtv.m3u8'
  }
];

const Dashboard = ({ isYoloOn }) => {
  const [videoKey, setVideoKey] = useState(Date.now()); 
  
  // Efek untuk me-refresh player saat status YOLO berubah (untuk CCTV lokal)
  useEffect(() => {
      setVideoKey(Date.now());
  }, [isYoloOn]);

  return (
    <div className="video-grid">
      {cctvStreams.map(stream => {
        let videoSrc;
        
        // LOGIKA BARU: Cek apakah stream memiliki externalUrl
        if (stream.externalUrl) {
            // Jika eksternal, gunakan URL langsung
            videoSrc = stream.externalUrl;
        } else {
            // Jika internal, gunakan logika path lokal (clean/annotated)
            const streamType = isYoloOn ? 'annotated' : 'clean';
            videoSrc = `/hls/${stream.id}/${streamType}.m3u8`;
        }
        
        return (
          <div key={stream.id} className="cctv-item">
            <VideoPlayer key={`${stream.id}-${videoKey}`} src={videoSrc} />
            <p className="cctv-title">{stream.title}</p>
          </div>
        );
      })}
    </div>
  );
};

export default Dashboard;