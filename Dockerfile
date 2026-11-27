FROM eclipse-temurin:21-jre
WORKDIR /app
COPY target/fia-academico-1.0.0.jar app.jar
COPY demo-publica/ ./demo-publica/
RUN mkdir -p /var/data && printf "RUNSCRIPT FROM '/app/demo-publica/fia-v3-backup.sql';\n" > /var/data/demo-load.sql
ENV SPRING_DATASOURCE_URL=jdbc:h2:file:/var/data/fia-demo;MODE=Oracle;AUTO_SERVER=TRUE
ENV SPRING_SQL_INIT_SCHEMA_LOCATIONS=file:/var/data/demo-load.sql
ENV APP_DEMO_SQL_PERSISTENCE=false
ENV SESSION_COOKIE_SECURE=true
ENV SERVER_FORWARD_HEADERS_STRATEGY=framework
CMD ["sh", "-c", "exec java -jar app.jar --spring.profiles.active=demo --server.address=0.0.0.0 --server.port=${PORT:-10000}"]
