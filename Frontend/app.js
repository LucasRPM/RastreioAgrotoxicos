const API_URL = "http://127.0.0.1:8000";

// Mapeamento das tabelas permitidas e seus campos pesquisáveis
const tableFields = {
    "AGROTOXICOS": [
        { value: "id", label: "ID do Produto" },
        { value: "Lote", label: "Lote" },
        { value: "Status", label: "Status (ex: EM USO)" },
        { value: "fabricante", label: "ID do Fabricante" },
        { value: "posse_atual", label: "ID da Posse Atual" }
    ],
    "ENTIDADES": [
        { value: "id", label: "ID da Entidade" },
        { value: "Nome", label: "Nome da Empresa" },
        { value: "CPFCNPJ", label: "CPF / CNPJ" },
        { value: "Tipo", label: "Tipo (ex: FABRICANTE)" }
    ],
    "PROFISSIONAIS": [
        { value: "id", label: "ID do Profissional" },
        { value: "Nome", label: "Nome" },
        { value: "CPF", label: "CPF" },
        { value: "CREDENCIAL", label: "Registro (ex: CREA)" }
    ],
    "RECEITAS": [
        { value: "id", label: "ID da Receita" },
        { value: "id_profissional", label: "ID do Profissional" },
        { value: "data", label: "Data de Emissão" }
    ],
    "MOVIMENTAÇÕES": [
        { value: "id", label: "ID do Registro" },
        { value: "Agrotoxico_id", label: "ID do Agrotóxico" },
        { value: "Entidade_origem", label: "ID Entidade Origem" },
        { value: "Entidade_destino", label: "ID Entidade Destino" }
    ]
};

// Elementos do DOM
const entityTypeSelect = document.getElementById("entityType");
const searchFieldSelect = document.getElementById("searchField");
const searchInput = document.getElementById("searchValue");
const searchBtn = document.getElementById("searchBtn");
const searchForm = document.getElementById("searchForm");

const emptyState = document.getElementById("emptyState");
const errorState = document.getElementById("errorState");
const resultsTable = document.getElementById("resultsTable");
const tableHead = document.getElementById("tableHead");
const tableBody = document.getElementById("tableBody");
const resultsCount = document.getElementById("resultsCount");

// Evento: Quando selecionar a Tabela (Dropdown 1)
entityTypeSelect.addEventListener("change", (e) => {
    const selectedTable = e.target.value;
    
    // Limpa dropdown 2
    searchFieldSelect.innerHTML = '<option value="" disabled selected>Selecione o campo...</option>';
    
    // Popula dropdown 2 baseado na Tabela
    if (tableFields[selectedTable]) {
        tableFields[selectedTable].forEach(field => {
            const option = document.createElement("option");
            option.value = field.value;
            option.textContent = field.label;
            searchFieldSelect.appendChild(option);
        });
        
        searchFieldSelect.disabled = false;
    } else {
        searchFieldSelect.disabled = true;
    }
    
    // Reseta resto do formulário
    searchInput.value = "";
    searchInput.disabled = true;
    searchBtn.disabled = true;
});

// Evento: Quando selecionar o Campo (Dropdown 2)
searchFieldSelect.addEventListener("change", () => {
    searchInput.disabled = false;
    searchInput.focus();
});

// Evento: Quando digitar na busca
searchInput.addEventListener("input", (e) => {
    searchBtn.disabled = e.target.value.trim() === "";
});

// Formulário Submit (Buscar Dados)
searchForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    
    const tabela = entityTypeSelect.value;
    const campo = searchFieldSelect.value;
    const valor = searchInput.value.trim();
    
    if (!tabela || !campo || !valor) return;
    
    await realizarBusca(tabela, campo, valor);
});

async function realizarBusca(tabela, campo, valor) {
    // Resetando UI para estado de carregamento
    emptyState.classList.add("hidden");
    errorState.classList.add("hidden");
    resultsTable.classList.add("hidden");
    resultsCount.classList.add("hidden");
    
    searchBtn.disabled = true;
    searchBtn.textContent = "Buscando...";
    
    try {
        const queryParams = new URLSearchParams({
            tabela: tabela,
            campo: campo,
            valor: valor
        });
        
        const response = await fetch(`${API_URL}/busca_universal?${queryParams.toString()}`);
        const data = await response.json();
        
        if (data.erro) {
            throw new Error(data.erro);
        }
        
        renderizarTabela(data);
        
    } catch (error) {
        console.error("Erro:", error);
        errorState.textContent = error.message || "Erro de conexão com o servidor.";
        errorState.classList.remove("hidden");
    } finally {
        searchBtn.disabled = false;
        searchBtn.textContent = "Buscar Dados";
    }
}

function renderizarTabela(dados) {
    tableHead.innerHTML = "";
    tableBody.innerHTML = "";
    
    if (!dados || dados.length === 0) {
        emptyState.textContent = "A busca não encontrou resultados.";
        emptyState.classList.remove("hidden");
        return;
    }
    
    // Pega as chaves do primeiro objeto para criar as colunas dinamicamente
    const colunas = Object.keys(dados[0]);
    
    // Verifica se estamos listando Agrotóxicos para injetar a coluna de Ações
    const isAgrotoxico = entityTypeSelect.value === "AGROTOXICOS";
    
    // Renderiza Header (th)
    const headerRow = document.createElement("tr");
    colunas.forEach(coluna => {
        const th = document.createElement("th");
        th.textContent = coluna.replace(/_/g, " "); // Troca underline por espaço
        headerRow.appendChild(th);
    });
    
    if (isAgrotoxico) {
        const thAcao = document.createElement("th");
        thAcao.textContent = "AÇÕES";
        headerRow.appendChild(thAcao);
    }
    tableHead.appendChild(headerRow);
    
    // Renderiza Linhas (td)
    dados.forEach(registro => {
        const tr = document.createElement("tr");
        colunas.forEach(coluna => {
            const td = document.createElement("td");
            td.textContent = registro[coluna] !== null ? registro[coluna] : "---";
            
            // Destaque visual para Status
            if (coluna === "Status") {
                if (registro[coluna] === "EM USO") td.style.color = "#D97706";
                else if (registro[coluna] === "LACRADO") td.style.color = "#059669";
                else if (registro[coluna] === "VENCIDO") td.style.color = "#DC2626";
            }
            
            tr.appendChild(td);
        });
        
        if (isAgrotoxico) {
            const tdAcao = document.createElement("td");
            const btnRota = document.createElement("button");
            btnRota.className = "btn";
            btnRota.style.backgroundColor = "#EEF2FF";
            btnRota.style.color = "var(--primary-color)";
            btnRota.innerHTML = "🛤️ Rota";
            btnRota.onclick = () => abrirLinhaDoTempo(registro["id"]);
            tdAcao.appendChild(btnRota);
            tr.appendChild(tdAcao);
        }
        
        tableBody.appendChild(tr);
    });
    
    // Atualiza o contador de resultados
    resultsCount.textContent = `${dados.length} registro${dados.length > 1 ? 's' : ''}`;
    resultsCount.classList.remove("hidden");
    resultsTable.classList.remove("hidden");
}

// ==========================================
// TIMELINE UX (HISTÓRICO)
// ==========================================
async function abrirLinhaDoTempo(idAgrotoxico) {
    const modal = document.getElementById("timelineModal");
    const container = document.getElementById("timelineContainer");
    
    container.innerHTML = "<p>Carregando histórico...</p>";
    modal.classList.remove("hidden");
    
    try {
        const response = await fetch(`${API_URL}/agrotoxico/${idAgrotoxico}/historico`);
        const dados = await response.json();
        
        if (dados.erro) throw new Error(dados.erro);
        
        if (dados.length === 0) {
            container.innerHTML = "<p>Nenhuma movimentação encontrada para esta embalagem.</p>";
            return;
        }
        
        container.innerHTML = "";
        
        dados.forEach((mov, index) => {
            // Formata a data bonitinha
            const dataObj = new Date(mov.Data_hora);
            const dataFormatada = dataObj.toLocaleString('pt-BR');
            
            // Ícones de entidades
            const getIcone = (tipo) => {
                if (tipo === "FABRICANTE") return "🏭";
                if (tipo === "PRODUTOR") return "🧑‍🌾";
                if (tipo === "DISTRIBUIDOR") return "🚛";
                if (tipo === "UNIDADE") return "♻️";
                return "🏢";
            };

            const iconeOrigem = getIcone(mov.Tipo_Origem);
            const iconeDestino = getIcone(mov.Tipo_Destino);
            
            const itemHtml = `
                <div class="timeline-item">
                    <div class="timeline-dot"></div>
                    <span class="timeline-date">${dataFormatada}</span>
                    <div class="timeline-content">
                        <div class="transfer-card">
                            <div class="transfer-block origin">
                                <span class="entity-type">${mov.Tipo_Origem || "Tipo"} ${iconeOrigem}</span>
                                <span class="entity-name">${mov.Origem || "Desconhecido"}</span>
                            </div>
                            
                            <div class="transfer-arrow">
                                ➔
                            </div>
                            
                            <div class="transfer-block destination">
                                <span class="entity-type">${iconeDestino} ${mov.Tipo_Destino || "Tipo"}</span>
                                <span class="entity-name">${mov.Destino || "Desconhecido"}</span>
                            </div>
                        </div>
                    </div>
                </div>
            `;
            container.innerHTML += itemHtml;
        });
        
    } catch (error) {
        console.error("Erro na timeline:", error);
        container.innerHTML = `<p style="color:red">Erro ao carregar histórico: ${error.message}</p>`;
    }
}

function fecharLinhaDoTempo() {
    document.getElementById("timelineModal").classList.add("hidden");
}
