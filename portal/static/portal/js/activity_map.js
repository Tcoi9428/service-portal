(function () {
    const mapNode = document.getElementById("activity-yandex-map");
    const pointsNode = document.getElementById("activity-map-points");
    const centerNode = document.getElementById("activity-map-center");

    if (!mapNode || !pointsNode || !centerNode || !window.ymaps3) {
        return;
    }

    const points = JSON.parse(pointsNode.textContent || "[]");
    const center = JSON.parse(centerNode.textContent || "[60.597465, 56.838011]");
    const zoom = Number(mapNode.dataset.mapZoom || 4);

    function markerIcon(kind) {
        const icons = {
            service: "⚙",
            repair: "◆",
            mine: "▣",
            truck: "●",
        };
        return icons[kind] || icons.service;
    }

    function createMarker(point) {
        const marker = document.createElement("article");
        marker.className = `ymap-activity-marker label-${point.label_position || "right"}`;
        marker.style.setProperty("--marker-color", point.marker_color || "#f97316");
        marker.innerHTML = `
            <span class="ymap-activity-pin" aria-hidden="true">${markerIcon(point.marker_icon)}</span>
            <div class="ymap-activity-card">
                <strong>${point.city}</strong>
                ${point.region ? `<small>${point.region}</small>` : ""}
                <p><b>${point.equipment_count}</b> ед. техники</p>
                <span>${point.equipment_types}</span>
            </div>
        `;
        return marker;
    }

    async function initMap() {
        await ymaps3.ready;
        const { YMap, YMapDefaultSchemeLayer, YMapDefaultFeaturesLayer, YMapMarker } = ymaps3;
        const map = new YMap(mapNode, {
            location: {
                center,
                zoom,
            },
        });

        map.addChild(new YMapDefaultSchemeLayer());
        map.addChild(new YMapDefaultFeaturesLayer());

        points.forEach((point) => {
            if (!Array.isArray(point.coordinates) || point.coordinates.length !== 2) {
                return;
            }
            map.addChild(new YMapMarker({ coordinates: point.coordinates }, createMarker(point)));
        });
    }

    initMap().catch((error) => {
        mapNode.classList.add("activity-map-error");
        mapNode.innerHTML = `
            <div class="activity-map-empty">
                <strong>Карта временно недоступна</strong>
                <span>${error.message || "Проверьте API-ключ Yandex Maps и подключение к сети."}</span>
            </div>
        `;
    });
})();
