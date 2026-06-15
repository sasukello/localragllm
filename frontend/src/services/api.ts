import axios from 'axios';

const API_BASE_URL = '/api';

export interface QueryRequest {
  question: string;
  top_k?: number;
  threshold?: number;
  temperature?: number;
  max_tokens?: number;
  stream?: boolean;
  include_sources?: boolean;
}

export interface QueryResponse {
  question: string;
  answer: string;
  processing_time: number;
  documents_retrieved: number;
  sources?: Array<{
    chunk_id: string;
    document_id: string;
    filename: string;
    score: number;
    content_preview: string;
  }>;
}

export interface HealthResponse {
  status: string;
  service: string;
}

class RAGService {
  async checkHealth(): Promise<HealthResponse> {
    const response = await axios.get(`${API_BASE_URL}/health/`);
    return response.data;
  }

  async query(request: QueryRequest): Promise<QueryResponse> {
    const response = await axios.post(`${API_BASE_URL}/query/`, request, {
      timeout: 300000 // 5 minutos de timeout
    });
    return response.data;
  }

  async queryStream(
    request: QueryRequest,
    onMessage: (data: any) => void,
    onError: (error: any) => void,
    onComplete: () => void
  ) {
    try {
      const response = await fetch(`${API_BASE_URL}/query/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ ...request, stream: true }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const reader = response.body?.getReader();
      const decoder = new TextDecoder();

      if (!reader) {
        throw new Error('No reader available');
      }

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value);
        const lines = chunk.split('\n');

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const data = JSON.parse(line.slice(6));
              onMessage(data);
            } catch (e) {
              console.error('Error parsing SSE data:', e);
            }
          }
        }
      }

      onComplete();
    } catch (error) {
      onError(error);
    }
  }

  async uploadDocument(file: File): Promise<any> {
    const formData = new FormData();
    formData.append('file', file);

    const response = await axios.post(`${API_BASE_URL}/documents/upload`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  }

  async getDocumentStats(): Promise<any> {
    const response = await axios.get(`${API_BASE_URL}/documents/stats`);
    return response.data;
  }
}

export default new RAGService();
