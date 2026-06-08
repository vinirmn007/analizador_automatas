/**
 * script.js — Lógica del frontend para el Evaluador de Fórmulas Lógicas.
 */

document.addEventListener('DOMContentLoaded', () => {

    // ------------------------------------------------------------------
    // Referencias a elementos del DOM
    // ------------------------------------------------------------------
    const form = document.getElementById('parse-form');
    const input = document.getElementById('expression-input');
    const statusMsg = document.getElementById('status-message');
    const emptyState = document.getElementById('empty-state');
    const treeContainer = document.getElementById('tree-container');
    
    // Secciones y paneles
    const resultPanel = document.getElementById('result-panel');
    const tokenSection = document.getElementById('token-section');
    const derivationSection = document.getElementById('derivation-section');
    
    // Elementos de variables
    const checkA = document.getElementById('var-A');
    const checkB = document.getElementById('var-B');
    const checkC = document.getElementById('var-C');
    const statusA = document.getElementById('status-A');
    const statusB = document.getElementById('status-B');
    const statusC = document.getElementById('status-C');
    const cardA = document.getElementById('card-A');
    const cardB = document.getElementById('card-B');
    const cardC = document.getElementById('card-C');
    const randomVarsBtn = document.getElementById('random-vars-btn');
    
    // Resultados específicos
    const finalResultBadge = document.getElementById('final-result-badge');

    // ------------------------------------------------------------------
    // Sincronización y Actualización Visual de las Variables (True / False)
    // ------------------------------------------------------------------
    function updateVariableUI(checkbox, labelElement, cardElement) {
        const isTrue = checkbox.checked;
        if (isTrue) {
            labelElement.textContent = 'VERDADERO';
            labelElement.className = 'var-status status-true';
            cardElement.style.borderColor = 'rgba(16, 185, 129, 0.3)';
        } else {
            labelElement.textContent = 'FALSO';
            labelElement.className = 'var-status status-false';
            cardElement.style.borderColor = 'var(--glass-border)';
        }
    }

    // Inicializar UI de variables
    updateVariableUI(checkA, statusA, cardA);
    updateVariableUI(checkB, statusB, cardB);
    updateVariableUI(checkC, statusC, cardC);

    // Event listeners para cambios manuales en los switches
    checkA.addEventListener('change', () => updateVariableUI(checkA, statusA, cardA));
    checkB.addEventListener('change', () => updateVariableUI(checkB, statusB, cardB));
    checkC.addEventListener('change', () => updateVariableUI(checkC, statusC, cardC));

    // Generar valores aleatorios para variables
    randomVarsBtn.addEventListener('click', () => {
        checkA.checked = Math.random() < 0.5;
        checkB.checked = Math.random() < 0.5;
        checkC.checked = Math.random() < 0.5;
        
        updateVariableUI(checkA, statusA, cardA);
        updateVariableUI(checkB, statusB, cardB);
        updateVariableUI(checkC, statusC, cardC);

        // Si hay una expresión en el input, re-evaluar automáticamente con los nuevos valores
        if (input.value.trim()) {
            form.dispatchEvent(new Event('submit', { cancelable: true, bubbles: true }));
        }
    });

    // ------------------------------------------------------------------
    // Evento Submit: Envío y Evaluación de la Expresión
    // ------------------------------------------------------------------
    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        const expression = input.value.trim();
        if (!expression) return;

        // Limpiar mensajes y estados anteriores
        statusMsg.className = 'status-message hidden';
        statusMsg.innerHTML = '';

        // Capturar los valores actuales de A, B y C
        const variables = {
            'A': checkA.checked,
            'B': checkB.checked,
            'C': checkC.checked
        };

        try {
            const response = await fetch('http://localhost:8000/api/parse', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ expression, variables })
            });

            const data = await response.json();

            if (response.ok) {
                showStatus('Fórmula válida y evaluada correctamente.', 'success');
                
                // Mostrar paneles de resultados
                resultPanel.classList.remove('hidden');
                
                // 1. Mostrar resultado final
                const resFinal = data.evaluation.resultado;
                finalResultBadge.className = `result-badge ${resFinal ? 'badge-true' : 'badge-false'}`;
                finalResultBadge.querySelector('span').textContent = resFinal ? 'VERDADERO' : 'FALSO';

                // 2. Renderizar tabla de evaluación paso a paso
                drawEvaluationTable(data.evaluation.pasos);

                // 3. Renderizar tabla de tokens
                drawTokenTable(data.tokens);

                // 4. Renderizar tabla de derivación
                drawDerivationTable(data.derivation);

                // 5. Dibujar el árbol sintáctico
                drawTree(data.tree);

            } else {
                showStatus(`Error: ${data.detail}`, 'error');
                clearAllResults();
            }

        } catch (error) {
            showStatus('Error de conexión con el servidor de la API en el puerto 8000.', 'error');
            clearAllResults();
        }
    });

    // ------------------------------------------------------------------
    // Funciones Auxiliares para mostrar Estados y Limpiar Tablas
    // ------------------------------------------------------------------
    function showStatus(text, type) {
        statusMsg.innerHTML = text;
        statusMsg.className = `status-message status-${type}`;
    }

    function clearAllResults() {
        resultPanel.classList.add('hidden');
        tokenSection.classList.add('hidden');
        derivationSection.classList.add('hidden');
        clearTree();
    }

    function clearTree() {
        const svg = d3.select("#tree-container svg");
        if (!svg.empty()) svg.remove();
        emptyState.style.display = 'block';
    }

    // ------------------------------------------------------------------
    // drawEvaluationTable: Llena la tabla con los pasos de resolución
    // ------------------------------------------------------------------
    function drawEvaluationTable(pasos) {
        const tbody = document.querySelector('#evaluation-table tbody');
        tbody.innerHTML = '';

        if (!pasos || pasos.length === 0) {
            const tr = document.createElement('tr');
            tr.innerHTML = `<td colspan="5" style="text-align: center; color: var(--text-secondary);">No se requirieron pasos de evaluación (ej. fórmula trivial o variable única).</td>`;
            tbody.appendChild(tr);
            return;
        }

        pasos.forEach(p => {
            const tr = document.createElement('tr');
            const resColor = p.resultado ? 'var(--success)' : 'var(--error)';
            const resText = p.resultado ? 'VERDADERO' : 'FALSO';
            
            tr.innerHTML = `
                <td>Paso ${p.paso}</td>
                <td>${p.operacion}</td>
                <td>${p.subexpresion}</td>
                <td>${p.valores}</td>
                <td style="color: ${resColor}; font-weight: bold;">${resText}</td>
            `;
            tbody.appendChild(tr);
        });
    }

    // ------------------------------------------------------------------
    // drawTokenTable: Llena la tabla de tokens
    // ------------------------------------------------------------------
    function drawTokenTable(tokens) {
        const tbody = document.querySelector('#token-table tbody');
        tbody.innerHTML = '';

        tokens.forEach(t => {
            const tr = document.createElement('tr');
            tr.innerHTML = `<td>${t.tipo}</td><td>${t.lexema}</td>`;
            tbody.appendChild(tr);
        });

        tokenSection.classList.remove('hidden');
    }

    // ------------------------------------------------------------------
    // drawDerivationTable: Llena la tabla de derivación gramatical
    // ------------------------------------------------------------------
    function drawDerivationTable(steps) {
        const tbody = document.querySelector('#derivation-table tbody');
        tbody.innerHTML = '';

        steps.forEach(s => {
            const tr = document.createElement('tr');
            tr.innerHTML = `<td>${s.paso}</td><td>${s.produccion}</td><td>${s.forma}</td>`;
            tbody.appendChild(tr);
        });

        derivationSection.classList.remove('hidden');
    }

    // ------------------------------------------------------------------
    // drawTree: Genera el diagrama jerárquico del árbol con D3.js
    // ------------------------------------------------------------------
    function drawTree(treeData) {
        clearTree();
        emptyState.style.display = 'none';

        const width = treeContainer.clientWidth;
        const height = treeContainer.clientHeight;
        const margin = { top: 50, right: 60, bottom: 50, left: 60 };

        // Crear contenedor SVG con Zoom interactivo
        const svg = d3.select("#tree-container").append("svg")
            .attr("width", width)
            .attr("height", height)
            .call(d3.zoom().on("zoom", (event) => {
                svgGroup.attr("transform", event.transform);
            }))
            .append("g");

        const svgGroup = svg; // Grupo para aplicar transformaciones de zoom

        // Diseñar layout del árbol
        const treemap = d3.tree().size([
            width - margin.left - margin.right,
            height - margin.top - margin.bottom
        ]);

        let nodes = d3.hierarchy(treeData, d => d.children);
        nodes = treemap(nodes);

        // Dibujar conectores (líneas de enlace)
        svgGroup.selectAll(".link")
            .data(nodes.descendants().slice(1))
            .enter().append("path")
            .attr("class", "link")
            .attr("d", d => {
                return "M" + d.x + "," + d.y
                    + "C" + d.x + "," + (d.y + d.parent.y) / 2
                    + " " + d.parent.x + "," + (d.y + d.parent.y) / 2
                    + " " + d.parent.x + "," + d.parent.y;
            });

        // Dibujar nodos
        const node = svgGroup.selectAll(".node")
            .data(nodes.descendants())
            .enter().append("g")
            .attr("class", "node")
            .attr("transform", d => `translate(${d.x}, ${d.y})`);

        // Dibujar círculos
        node.append("circle").attr("r", 9);

        // Agregar etiquetas de texto con lógica de posicionamiento vertical
        node.append("text")
            .attr("dy", d => d.children ? -18 : 22)
            .style("text-anchor", "middle")
            .text(d => d.data.name);

        // Centrar y escalar inicialmente
        const zoom = d3.zoom().on("zoom", (event) => {
            svgGroup.attr("transform", event.transform);
        });
        d3.select("#tree-container svg").call(
            zoom.transform,
            d3.zoomIdentity.translate(width / 2 - (width - margin.left - margin.right)/2, margin.top).scale(1)
        );
    }

    // Rediseñar al redimensionar ventana
    window.addEventListener('resize', () => {
        const svg = d3.select("#tree-container svg");
        if (!svg.empty()) {
            svg.attr("width", treeContainer.clientWidth)
               .attr("height", treeContainer.clientHeight);
        }
    });

    // ------------------------------------------------------------------
    // Botones de ejemplo: Cargar fórmula
    // ------------------------------------------------------------------
    const exampleBtns = document.querySelectorAll('.example-btn');
    exampleBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            input.value = btn.textContent;
            form.dispatchEvent(new Event('submit', { cancelable: true, bubbles: true }));
        });
    });

});


