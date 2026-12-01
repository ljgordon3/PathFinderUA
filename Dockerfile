FROM node:25-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN --mount=type=secret,id=build_ca \
    if [ -f /run/secrets/build_ca ]; then export NODE_EXTRA_CA_CERTS=/run/secrets/build_ca; fi; \
    npm ci
COPY index.html tsconfig.json vite.config.ts ./
COPY src ./src
COPY tests ./tests
COPY playwright.config.ts ./
COPY backend/data ./backend/data
RUN npm run build

FROM nginx:stable-alpine
COPY deploy/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=10s --start-period=20s CMD wget -q -T 5 -O /dev/null http://127.0.0.1:8080/api/health || exit 1
