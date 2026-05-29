import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  vus: 10,
  duration: '30s',
  thresholds: {
    http_req_failed: ['rate<0.01'],
    http_req_duration: ['p(95)<500'],
  },
};

export default function () {
  const url = 'http://localhost:8000/events';
  const payload = JSON.stringify({
    event_id: `k6-test-${__VU}-${__ITER}`,
    user_id: `user-${__VU}`,
    movie_id: `movie-${__ITER}`,
    event_type: "VIEW_STARTED",
    device_type: "DESKTOP",
    session_id: `session-${__VU}`,
    progress_seconds: 0
  });

  const params = {
    headers: {
      'Content-Type': 'application/json',
    },
  };

  const res = http.post(url, payload, params);
  check(res, {
    'is status 200': (r) => r.status === 200,
  });
  sleep(1);
}
