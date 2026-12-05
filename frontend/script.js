const API_URL = 'http://localhost:3000/api/contactos';

const form = document.getElementById('form-contacto');
const btnSubmit = document.getElementById('btn-submit');
const btnCancelar = document.getElementById('btn-cancelar');
const inputId = document.getElementById('contacto-id');
const inputNombre = document.getElementById('nombre');
const inputTelefono = document.getElementById('telefono');
const inputCorreo = document.getElementById('correo');
const inputEmpresa = document.getElementById('empresa');
const inputNotas = document.getElementById('notas');
const buscador = document.getElementById('buscador');
const mensajeDiv = document.getElementById('mensaje');
const listaDiv = document.getElementById('lista-contactos');

let contactosCache = []; // guardamos la última lista para poder filtrar sin volver a pedir a la API

// ---------- Helpers de UI ----------
function mostrarMensaje(texto, tipo) {
  // tipo: 'cargando' | 'error' | 'exito'
  mensajeDiv.textContent = texto;
  mensajeDiv.className = tipo;
}

function limpiarMensaje() {
  mensajeDiv.textContent = '';
  mensajeDiv.className = '';
}

// ---------- Renderizado ----------
function renderizarContactos(contactos) {
  if (contactos.length === 0) {
    listaDiv.innerHTML = '<p>No hay contactos para mostrar.</p>';
    return;
  }

  listaDiv.innerHTML = contactos.map(c => `
    <div class="contacto-card" data-id="${c._id}">
      <h3>${c.nombre}</h3>
      <p>📞 ${c.telefono}</p>
      ${c.correo ? `<p>✉️ ${c.correo}</p>` : ''}
      ${c.empresa ? `<p>🏢 ${c.empresa}</p>` : ''}
      ${c.notas ? `<p class="notas">${c.notas}</p>` : ''}
      <div class="acciones">
        <button class="btn-editar" data-id="${c._id}">Editar</button>
        <button class="btn-eliminar" data-id="${c._id}">Eliminar</button>
      </div>
    </div>
  `).join('');
}

// ---------- READ ----------
// mostrarCarga = false se usa después de crear/editar/eliminar
// para que el mensaje de éxito no se borre al recargar la lista
async function obtenerContactos(mostrarCarga = true) {
  if (mostrarCarga) mostrarMensaje('Cargando contactos...', 'cargando');
  try {
    const res = await fetch(API_URL);
    if (!res.ok) throw new Error('Error al obtener los contactos');
    const data = await res.json();
    contactosCache = data;
    renderizarContactos(data);
    if (mostrarCarga) limpiarMensaje();
  } catch (error) {
    mostrarMensaje(`Error: ${error.message}`, 'error');
  }
}

// ---------- CREATE / UPDATE ----------
form.addEventListener('submit', async (e) => {
  e.preventDefault();

  const contacto = {
    nombre: inputNombre.value.trim(),
    telefono: inputTelefono.value.trim(),
    correo: inputCorreo.value.trim(),
    empresa: inputEmpresa.value.trim(),
    notas: inputNotas.value.trim()
  };

  const id = inputId.value;
  const esEdicion = Boolean(id);

  mostrarMensaje(esEdicion ? 'Actualizando...' : 'Guardando...', 'cargando');

  try {
    const res = await fetch(esEdicion ? `${API_URL}/${id}` : API_URL, {
      method: esEdicion ? 'PUT' : 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(contacto)
    });

    const data = await res.json();

    if (!res.ok) {
      throw new Error(data.mensaje || 'Error al guardar el contacto');
    }

    mostrarMensaje(esEdicion ? 'Contacto actualizado ✅' : 'Contacto creado ✅', 'exito');
    resetFormulario();
    obtenerContactos(false);
  } catch (error) {
    mostrarMensaje(`Error: ${error.message}`, 'error');
  }
});

// ---------- DELETE ----------
async function eliminarContacto(id) {
  const confirmar = confirm('¿Seguro que quieres eliminar este contacto?');
  if (!confirmar) return;

  mostrarMensaje('Eliminando...', 'cargando');
  try {
    const res = await fetch(`${API_URL}/${id}`, { method: 'DELETE' });
    if (!res.ok) throw new Error('Error al eliminar el contacto');

    mostrarMensaje('Contacto eliminado ✅', 'exito');
    obtenerContactos(false);
  } catch (error) {
    mostrarMensaje(`Error: ${error.message}`, 'error');
  }
}

// ---------- Preparar edición ----------
function editarContacto(id) {
  const contacto = contactosCache.find(c => c._id === id);
  if (!contacto) return;

  inputId.value = contacto._id;
  inputNombre.value = contacto.nombre;
  inputTelefono.value = contacto.telefono;
  inputCorreo.value = contacto.correo || '';
  inputEmpresa.value = contacto.empresa || '';
  inputNotas.value = contacto.notas || '';

  btnSubmit.textContent = 'Guardar cambios';
  btnCancelar.style.display = 'inline-block';
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function resetFormulario() {
  form.reset();
  inputId.value = '';
  btnSubmit.textContent = 'Agregar contacto';
  btnCancelar.style.display = 'none';
}

btnCancelar.addEventListener('click', resetFormulario);

// ---------- Delegación de eventos para editar/eliminar ----------
listaDiv.addEventListener('click', (e) => {
  const id = e.target.dataset.id;
  if (!id) return;

  if (e.target.classList.contains('btn-editar')) {
    editarContacto(id);
  } else if (e.target.classList.contains('btn-eliminar')) {
    eliminarContacto(id);
  }
});

// ---------- Buscador (filtro por nombre) ----------
buscador.addEventListener('input', () => {
  const termino = buscador.value.toLowerCase();
  const filtrados = contactosCache.filter(c =>
    c.nombre.toLowerCase().includes(termino)
  );
  renderizarContactos(filtrados);
});

// ---------- Carga inicial ----------
obtenerContactos();