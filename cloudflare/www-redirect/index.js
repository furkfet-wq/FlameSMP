// www.flamesmp-store.com -> https://flamesmp-store.com (same path and query)
export default {
  fetch(request) {
    const u = new URL(request.url);
    return new Response(null, {
      status: 301,
      headers: {
        Location: 'https://flamesmp-store.com' + u.pathname + u.search,
        'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
      },
    });
  },
};
