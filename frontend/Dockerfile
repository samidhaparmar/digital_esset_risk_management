FROM ghcr.io/cirruslabs/flutter:3.29.3 AS build

WORKDIR /app

COPY pubspec.yaml .
RUN flutter pub get

COPY . .
RUN flutter build web --release

FROM nginx:1.27-alpine AS runtime

COPY --from=build /app/build/web /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
