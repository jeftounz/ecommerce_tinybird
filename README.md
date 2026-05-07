# eCommerce Real-Time Analytics - Tinybird Technical Test

Este repositorio contiene la solución a la prueba técnica para el rol de **Desarrollador Python con enfoque en Tinybird**. La solución implementa un pipeline de procesamiento de eventos de e-commerce en tiempo real, validación de datos y cálculo de métricas analíticas avanzadas utilizando el **Tinybird Python SDK (Forward)**.

## 🚀 Tecnologías Utilizadas
* **Python 3.11+**
* **Tinybird Forward (Python SDK):** Para la infraestructura como código (IaC).
* **uv:** Como gestor de paquetes y entornos de alta velocidad.
* **Tinybird Cloud:** Motor analítico basado en ClickHouse.

## 🛠️ Estructura del Proyecto
* `src/tinybird/tinybird_resources.py`: Definición de DataSources y Endpoints (Infrastructure as Code).
* `src/tinybird/client.py`: Configuración del cliente de Tinybird.
* `main.py`: Lógica principal que incluye la validación de eventos (Parte 1) y la interfaz de métricas (Parte 3).
* `.env.local`: Variables de entorno (Token y API URL).

## 📋 Requisitos e Instalación

1.  **Clonar el repositorio:**
    ```bash
    git clone <url-de-tu-repo>
    cd ecommerce_tinybird
    ```

2.  **Instalar dependencias con `uv`:**
    ```bash
    uv sync
    ```

3.  **Configurar variables de entorno:**
    Crea un archivo `.env.local` con tus credenciales de Tinybird:
    ```env
    TINYBIRD_TOKEN=tu_admin_token
    TINYBIRD_API_URL=[https://api.us-east.aws.tinybird.co](https://api.us-east.aws.tinybird.co)
    ```

## ⚙️ Despliegue y Ejecución

1.  **Desplegar infraestructura en Tinybird Cloud:**
    ```bash
    uv run tinybird deploy --remote
    ```

2.  **Ejecutar la prueba de procesamiento y métricas:**
    ```bash
    uv run python main.py
    ```

---

## 🧠 Diseño de la Solución (Parte 4)

### 1. Modelado en Tinybird
Se optó por un DataSource con motor **`ReplacingMergeTree`**. Esta es la mejor práctica en Tinybird para manejar eventos que pueden recibir actualizaciones o re-ingestas, utilizando el `event_id` como clave de ordenamiento para garantizar la integridad de los datos.

### 2. Pipes y Transformaciones
Se implementó el pipe `ecommerce_metrics` utilizando **agregaciones condicionales** (`sumIf`, `uniqExactIf`). Esto permite calcular KPIs complejos (Revenue, Conversión, Usuarios Únicos) en una sola pasada sobre los datos (Single Pass), minimizando el uso de cómputo y mejorando los tiempos de respuesta.

### 3. Estrategia de Deduplicación
Se aplicó un enfoque de **Doble Capa**:
* **Capa de Aplicación:** Validación en Python mediante un `set()` para eliminar duplicados inmediatos en el lote de entrada.
* **Capa de Almacenamiento:** Uso de `engine_sorting_key` en Tinybird para realizar la deduplicación física asíncrona en el motor OLAP.

### 4. Escalabilidad
Para escalar a millones de eventos:
* **Batching:** Implementación de ingestas por lotes (10k+ registros) para optimizar el rendimiento de escritura en ClickHouse.
* **Materialized Views:** Transformación de las métricas en vistas materializadas para pre-calcular resultados en tiempo de ingesta, permitiendo consultas de milisegundos sobre billones de filas.

---
**Candidato:** Jesús González  
**Fecha:** 07 de Mayo de 2026