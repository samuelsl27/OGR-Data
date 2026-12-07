"""Spanish of the main window, plots, animation, stiffness, table field and graph editor (spec 024)."""

ES = {
    # ------------------------------------------------------------ menus
    "File": "Archivo",
    "New Project": "Nuevo proyecto",
    "Import .roc…": "Importar .roc…",
    "Exit": "Salir",
    "Undo": "Deshacer",
    "Redo": "Rehacer",
    "Undo {0}": "Deshacer {0}",
    "Redo {0}": "Rehacer {0}",
    "Copy material": "Copiar material",
    "Copy data": "Copiar datos",
    "Copy plot": "Copiar gráfica",
    "Materials": "Materiales",
    "Add Material": "Añadir material",
    "Add Rock Template": "Añadir plantilla de roca",
    "Add Soil Template": "Añadir plantilla de suelo",
    "Duplicate Material": "Duplicar material",
    "Rename Material": "Renombrar material",
    "Delete Material": "Eliminar material",
    "Failure States": "Estados de rotura",
    "Define Failure States…": "Definir estados de rotura…",
    "Tests": "Ensayos",
    "Define Test Simulations…": "Definir simulaciones de ensayo…",
    "Define Stress Paths…": "Definir trayectorias de tensiones…",
    "Calibrate…": "Calibrar…",
    "Compute": "Calcular",
    "Analysis": "Análisis",
    "Stress Sampler": "Muestreador de tensiones",
    "Instantaneous MC Sampler": "Muestreador de MC instantáneo",
    "Overlay MC Envelope": "Superponer envolvente de MC",
    "Overlay Mogi Line": "Superponer línea de Mogi",
    "Material Database…": "Base de datos de materiales…",
    "Report Generator…": "Generador de informes…",
    "Add View To Report": "Añadir vista al informe",
    "Manage Report View…": "Gestionar vistas del informe…",
    "View": "Vista",  # as OGR-Slip2D (and the report's "View" column)
    "Theme": "Tema",
    "Light": "Claro",
    "Dark": "Oscuro",
    "Graph Editor…": "Editor de gráficas…",
    "Help": "Ayuda",
    "About OGR Data": "Acerca de OGR Data",
    "<b>OGR Data</b> {0}<br/>Rock and soil material properties for the OpenGeoRock suite.<br/>"
    "Design language: OGR-Slip2D (QGIS-inspired).": "<b>OGR Data</b> {0}<br/>Propiedades de materiales de roca y suelo "
    "para la suite OpenGeoRock.<br/>Lenguaje de diseño: OGR-Slip2D (inspirado en QGIS).",
    # ---------------------------------------------------------- sidebar
    "Custom": "Personalizada",  # (aplicación) personalizada; same key in es_report
    "General": "General",  # spec 031: (aplicación) general, the same word; same key in es_report
    # spec 031 RF-2: core.application.UNAVAILABLE_REASON
    "General, Tunnel and Slope need a Hoek-Brown criterion: they use sigci or the rock mass strength sigcm, "
    "which this criterion does not have.": "General, Túnel y Talud necesitan un criterio de Hoek-Brown: usan sigci "
    "o la resistencia global del macizo sigcm, que este criterio no tiene.",
    "Tunnel": "Túnel",
    "Slope": "Talud",
    "Tunnel depth": "Profundidad del túnel",
    "Slope height": "Altura del talud",
    "Unit weight": "Peso específico",
    "Parameters": "Parámetros",
    "Failure criterion": "Criterio de rotura",
    "Soil classifier (USCS)…": "Clasificador de suelos (USCS)…",
    "Fit lab data…": "Ajustar datos de laboratorio…",
    "Material name": "Nombre del material",
    "Stress unit": "Unidad de tensión",
    "Project title": "Título del proyecto",
    "Application (sigma3max range)": "Aplicación (rango de sigma3max)",
    # spec 031 RF-12, RF-16
    "Application set to Custom: {0} has no sigcm; sig3max stays at {1} (Ctrl+Z undoes it).":
        "Aplicación cambiada a Personalizada: {0} no tiene sigcm; sig3max se queda en {1} (Ctrl+Z lo deshace).",
    "Must be greater than 0 kN/m3.": "Debe ser mayor que 0 kN/m3.",
    "Must be greater than 0 m.": "Debe ser mayor que 0 m.",
    # spec 031 RF-9: where a computed sigma3max comes from
    "Calculated: sigci/4 (Hoek et al. 2002, range of sigcm)": "Calculado: sigci/4 (Hoek et al. 2002, rango de sigcm)",
    "Calculated: Hoek et al. (2002), eq. 18 (tunnels)": "Calculado: Hoek et al. (2002), ec. 18 (túneles)",
    "Calculated: Hoek et al. (2002), eq. 19 (slopes)": "Calculado: Hoek et al. (2002), ec. 19 (taludes)",
    "sig3max (envelope range)": "sig3max (rango de la envolvente)",
    "Computed": "Resultados",
    "envelope not available for this criterion yet": "envolvente aún no disponible para este criterio",
    "Pick": "Elegir",
    "Duplicate": "Duplicar",
    "Delete": "Eliminar",
    # ------------------------------------------------------ material tree
    "Rename": "Renombrar",
    "Automatic color": "Color automático",
    "Symbol": "Símbolo",
    "Edit Failure State…": "Editar estado de rotura…",
    "Edit Test Simulation…": "Editar simulación de ensayo…",
    "Edit Stress Path…": "Editar trayectoria de tensiones…",
    "Failure state": "Estado de rotura",
    "Test simulation": "Simulación de ensayo",
    "Stress path": "Trayectoria de tensiones",
    "Material color": "Color del material",
    # ----------------------------------------------------------- graphs
    "Principal Stresses": "Tensiones principales",
    "Shear - Normal Stresses": "Tensión tangencial - tensión normal",
    "sigma3 ({0})": "sigma3 ({0})",
    "sigma1 ({0})": "sigma1 ({0})",
    "normal stress ({0})": "tensión normal ({0})",
    "shear stress ({0})": "tensión tangencial ({0})",
    "Strength Graphs": "Gráficas de resistencia",
    "Stress Path Graphs": "Gráficas de trayectorias de tensiones",
    "Axial Stress vs Axial Strain": "Tensión axial frente a deformación axial",
    "Volumetric Strain vs Axial Strain": "Deformación volumétrica frente a deformación axial",
    "q vs Deviatoric Strain": "q frente a deformación desviadora",
    "q vs p": "q frente a p",
    "Axial Strain": "Deformación axial",
    "Axial Stress": "Tensión axial",
    "Volumetric Strain": "Deformación volumétrica",
    "Deviatoric Strain": "Deformación desviadora",
    # spec 042: title of a Stress Path Graph (i18n.graph_title) and the 27 axis variables (core.path_graphs)
    "{0} vs {1}": "{0} frente a {1}",
    "Not drawn: {0} ({1})": "Sin dibujar: {0} ({1})",
    "Animation Panel": "Panel de animación",
    "Axis Type": "Variables de los ejes",
    "Add Graph": "Añadir gráfica",
    "Add Graph…": "Añadir gráfica…",
    "Remove Graph": "Quitar gráfica",
    "Remove This Graph": "Quitar esta gráfica",
    "Remove this graph from the Stress Path Graphs tab.": "Quita esta gráfica de la pestaña de trayectorias.",
    "Restore Default Graphs": "Restaurar las gráficas por defecto",
    "Each series of a stress path graph has the colour of its stress path or test simulation.": (
        "Cada serie de una gráfica de trayectorias tiene el color de su trayectoria o de su simulación."
    ),
    "The tab holds at most six graphs.": "La pestaña admite como mucho seis gráficas.",
    "The tab keeps at least one graph.": "La pestaña conserva al menos una gráfica.",
    "the stress invariants of this configuration are not verified (spec 021)": (
        "los invariantes de tensión de esta configuración no están verificados (spec 021)"
    ),
    "not simulated: {0}": "sin simular: {0}",
    "Strain XX": "Deformación XX",
    "Strain YY": "Deformación YY",
    "Shear Strain XY": "Deformación angular XY",
    "Shear Strain XZ": "Deformación angular XZ",
    "Shear Strain ZY": "Deformación angular ZY",
    "Stress XX": "Tensión XX",
    "Stress YY": "Tensión YY",
    "Shear Stress XY": "Tensión tangencial XY",
    "Shear Stress XZ": "Tensión tangencial XZ",
    "Shear Stress ZY": "Tensión tangencial ZY",
    "Total Stress XX": "Tensión total XX",
    "Total Stress YY": "Tensión total YY",
    "Total Axial Stress": "Tensión axial total",
    "Total p": "p total",
    "Total sigma1": "sigma1 total",
    "Total sigma2": "sigma2 total",
    "Total sigma3": "sigma3 total",
    "Copy Graph as Image": "Copiar gráfica como imagen",
    "Save Graph as Image…": "Guardar gráfica como imagen…",
    "Export Graph to Excel (CSV)…": "Exportar gráfica a Excel (CSV)…",
    "Zoom Extents": "Ajustar a la extensión",
    "Save graph as image": "Guardar gráfica como imagen",
    "PNG image (*.png);;JPEG image (*.jpg);;BMP image (*.bmp)":
        "Imagen PNG (*.png);;Imagen JPEG (*.jpg);;Imagen BMP (*.bmp)",
    "Export graph to CSV": "Exportar gráfica a CSV",
    "There is no series to export on this plot.": "Esta gráfica no tiene series que exportar.",
    # ------------------------------------------------- status and messages
    "Material Database": "Base de datos de materiales",
    "Failure state '{0}' added to {1} ({2} points from record {3}).":
        "Estado de rotura «{0}» añadido a {1} ({2} puntos del registro {3}).",
    "Material created from database record {0}: GSI and D keep their defaults; set them for the rock mass.":
        "Material creado a partir del registro {0} de la base de datos: GSI y D conservan sus valores por defecto; "
        "ajústelos para el macizo rocoso.",
    "Stiffness": "Rigidez",
    "Erm is computed for Generalized Hoek-Brown materials only.":
        "Erm solo se calcula para materiales de Hoek-Brown generalizado.",
    "Compute: 1 test simulation computed": "Calcular: 1 simulación de ensayo calculada",
    "Compute: {0} test simulations computed": "Calcular: {0} simulaciones de ensayo calculadas",
    ", {0} not simulated": ", {0} sin simular",
    "View added to the report (1 view)": "Vista añadida al informe (1 vista)",
    "View added to the report ({0} views)": "Vista añadida al informe ({0} vistas)",
    "Save project": "Guardar proyecto",
    "OGR Data project (*.ogrdata)": "Proyecto de OGR Data (*.ogrdata)",
    "Save failed": "Error al guardar",
    "Import .roc file": "Importar archivo .roc",
    "Import failed": "Error al importar",
    "Unsaved changes": "Cambios sin guardar",
    "The project has unsaved changes. Save them?": "El proyecto tiene cambios sin guardar. ¿Desea guardarlos?",
    # -------------------------------------------------------- animation
    "Animation": "Animación",
    "▶ Play": "▶ Reproducir",
    "⏸ Pause": "⏸ Pausa",
    # -------------------------------------------------------- stiffness
    "Stiffness ({0})": "Rigidez ({0})",
    "CamClay Isotropic": "CamClay isótropo",
    "Elastic Parameter": "Parámetro elástico",
    "Poisson's Ratio": "Coeficiente de Poisson",
    "Young's Modulus": "Módulo de Young",
    "Shear Modulus": "Módulo de corte",
    "Shear modulus at reference": "Módulo de corte de referencia",
    "Reference pressure for shear modulus": "Presión de referencia del módulo de corte",
    "Modulus exponent": "Exponente del módulo",
    "Poisson's ratio": "Coeficiente de Poisson",
    "Minimum Shear Modulus": "Módulo de corte mínimo",
    "Young's modulus = rock mass modulus Erm (Generalized Hoek-Brown)":
        "Módulo de Young = módulo del macizo rocoso Erm (Hoek-Brown generalizado)",
    # ------------------------------------------------------ table field
    "Edit table (1 row)…": "Editar tabla (1 fila)…",
    "Edit table ({0} rows)…": "Editar tabla ({0} filas)…",
    "The table needs at least one row.": "La tabla necesita al menos una fila.",
    # ----------------------------------------------------- graph editor
    "Graph Editor": "Editor de gráficas",
    "Principal Stress Plot": "Gráfica de tensiones principales",
    "Normal/Shear Stress": "Tensión normal/tangencial",
    "Title and Axis": "Título y ejes",
    "Graph Display": "Visualización de la gráfica",
    "Series Display": "Visualización de las series",
    "default plot title": "título por defecto de la gráfica",
    "Title:": "Título:",
    "Axis Label Position": "Posición de las etiquetas de los ejes",
    "Outside": "Fuera",
    "Inside": "Dentro",
    "X-Axis:": "Eje X:",
    "Y-Axis:": "Eje Y:",
    "Axis Range": "Rango de los ejes",
    "Use Default Axis Range": "Usar el rango de ejes por defecto",
    "{0}-Axis": "Eje {0}",
    "Min:": "Mín.:",
    "Max:": "Máx.:",
    "Use Square Axis": "Usar ejes cuadrados",
    "Show grid": "Mostrar cuadrícula",
    "Series": "Serie",
    "Width": "Grosor",
    "Style": "Estilo",
    "Envelope": "Envolvente",
    "Equivalent MC": "MC equivalente",
    "MC tangent (sampler)": "Tangente de MC (muestreador)",
    "Mogi line": "Línea de Mogi",
    "{0} color": "Color: {0}",
    "default": "por defecto",
    "solid": "continua",
    "dashed": "discontinua",
    "dash-dot": "trazo y punto",
    "dotted": "punteada",
    "Language": "Idioma",
    # ------------------------------------------------ spec 025b: window layout
    "Stress range": "Rango de tensiones",
    "Results": "Resultados",
    "Results panel": "Panel de resultados",
    "Sampler": "Muestreador",
    "Toolbar": "Barra de herramientas",
    "Project Settings…": "Configuración del proyecto…",
    "No envelope for these parameters.": "No hay envolvente con estos parámetros.",
    "This criterion has no derived parameters: its strength parameters are the inputs.": (
        "Este criterio no tiene parámetros derivados: sus parámetros de resistencia son los datos de entrada."
    ),
    # ------------------------------------------------ spec 025c: menus and conventions
    "Open…": "Abrir…",
    "Save": "Guardar",
    "Save As…": "Guardar como…",
    "Recent Projects": "Proyectos recientes",
    "(none)": "(ninguno)",
    "Untitled": "Sin título",
    "Open project": "Abrir proyecto",
    "Open failed": "Error al abrir",
    "Saved {0}": "Guardado {0}",
    "{0} no longer exists: removed from Recent Projects.": "{0} ya no existe: se quita de Proyectos recientes.",
    # spec 044 RF-8: the project given on the command line (a double click on a .ogrdata)
    "{0} not found: a new project is open instead.": "No se encuentra {0}: se abre un proyecto nuevo.",
    "Keyboard Shortcuts": "Atajos de teclado",
    "Action": "Acción",
    "Shortcut": "Atajo",
    # ------------------------------------------------ spec 025d: empty states and confirmations
    "No stress paths or computed test simulations": "Sin trayectorias ni simulaciones calculadas",
    "This material has no stress paths or computed test simulations. Define one to fill these graphs:": (
        "Este material no tiene trayectorias de tensiones ni simulaciones calculadas. Defina una para ver estas gráficas:"
    ),
    "No computed test simulation to animate: define one in Tests > Define Test Simulations… and run Tests > Compute (F5).": (
        "No hay simulaciones calculadas que animar: defina una en Ensayos > Definir simulaciones de ensayo… "
        "y ejecute Ensayos > Calcular (F5)."
    ),
    "Deleted '{0}'. Undo (Ctrl+Z) brings it back.": "Eliminado «{0}». Deshacer (Ctrl+Z) lo recupera.",
    "A project keeps at least one material.": "Un proyecto conserva al menos un material.",
    "This graph has no data to export.": "Esta gráfica no tiene datos que exportar.",
    # ------------------------------------------------ spec 025f: help, accessibility, progress
    "Unit": "Unidad",
    "Typical range": "Rango típico",
    "Source": "Fuente",
    "Computing test simulations…": "Calculando las simulaciones de ensayo…",
    "Compute cancelled: {0} of {1} test simulations computed": "Cálculo cancelado: {0} de {1} simulaciones calculadas",
    "Field estimates of the uniaxial compressive strength (Hoek, Practical Rock Engineering, Table 2; grades after Brown 1981).": (
        "Estimaciones de campo de la resistencia a compresión simple (Hoek, Practical Rock Engineering, tabla 2; grados según Brown 1981)."
    ),
    "Values of the constant mi by rock group (Hoek, Practical Rock Engineering, Table 3).": (
        "Valores de la constante mi por grupo de roca (Hoek, Practical Rock Engineering, tabla 3)."
    ),
    "GSI chart (Marinos and Hoek 2000) and quantified GSI (Hoek, Carter and Diederichs 2013).": (
        "Carta del GSI (Marinos y Hoek 2000) y GSI cuantificado (Hoek, Carter y Diederichs 2013)."
    ),
    "Guidelines for the disturbance factor D (Hoek, Carranza-Torres and Corkum 2002, Table 1).": (
        "Guía para el factor de alteración D (Hoek, Carranza-Torres y Corkum 2002, tabla 1)."
    ),
    "Ei = MR x sigci, with MR after Deere (1968) and Palmstrom and Singh (2001) (Hoek, Practical Rock Engineering).": (
        "Ei = MR x sigci, con MR según Deere (1968) y Palmstrom y Singh (2001) (Hoek, Practical Rock Engineering)."
    ),
    "Basic friction angle and the residual one with the Schmidt rebound correction (FHWA 1989, after Barton).": (
        "Ángulo de rozamiento básico y el residual con la corrección del martillo Schmidt (FHWA 1989, según Barton)."
    ),
    "JRC from the profiles of Barton and Choubey (1977), with the scale correction of Barton and Bandis (1982).": (
        "JRC a partir de los perfiles de Barton y Choubey (1977), con la corrección de escala de Barton y Bandis (1982)."
    ),
    "JCS from field estimates of strength (Hoek, Table 2; FHWA 1989, Table II), with the scale correction of Barton and Bandis (1982).": (
        "JCS a partir de estimaciones de campo de la resistencia (Hoek, tabla 2; FHWA 1989, tabla II), con la corrección de escala "
        "de Barton y Bandis (1982)."
    ),
    "Typical c and phi of compacted soils by USCS group (UFC 3-220-01N, Table 8-3.1; SP: NAVFAC DM-7.2, Table 1).": (
        "c y phi típicos de suelos compactados por grupo USCS (UFC 3-220-01N, tabla 8-3.1; SP: NAVFAC DM-7.2, tabla 1)."
    ),
    # ------------------------------------------------ spec 026
    "OGR Data does not use this value in any calculation yet; it is kept in the project and the clipboard.": (
        "OGR Data todavía no usa este valor en ningún cálculo; se conserva en el proyecto y en el portapapeles."
    ),
    # spec 028: Generalized Hoek-Brown defined by mb, s and a
    "Define by not changed: {0}": "«Definir por» no ha cambiado: {0}",
    "not given": "sin dar",
    "not computed": "sin calcular",
    "Not computed: correct the values marked in the parameters.":
        "Sin calcular: corrija los valores señalados en los parámetros.",
    "Deduce Equivalent GSI": "Deducir GSI equivalente",
    "Write the GSI, mi and D that give exactly these mb, s and a (Hoek et al. 2002, eqs. 3-5 "
    "solved backwards) and switch to GSI, so the Erm methods can be used. Near a = 0.5 the "
    "GSI is very sensitive to a.": (
        "Escribe el GSI, mi y D que dan exactamente estos mb, s y a (Hoek et al. 2002, ecs. 3-5 "
        "despejadas) y pasa a GSI, para poder usar los métodos de Erm. Cerca de a = 0,5 el GSI es "
        "muy sensible a a."
    ),
    "Equivalent GSI = {0}, mi = {1}, D = {2}; Define by is now GSI (Ctrl+Z undoes it).":
        "GSI equivalente = {0}, mi = {1}, D = {2}; «Definir por» es ahora GSI (Ctrl+Z lo deshace).",
    "No Erm: with Define by mb, s, a type the rock mass modulus Erm in the parameters.":
        "Sin Erm: con «Definir por» mb, s, a escriba el módulo del macizo rocoso Erm en los parámetros.",
    # spec 032: equivalent Mohr-Coulomb material
    "Create Equivalent Mohr-Coulomb Material": "Crear material Mohr-Coulomb equivalente",
    "{0} (equivalent MC)": "{0} (MC equivalente)",
    "Created '{0}': c = {1}, phi = {2}. The fit holds only for {3} from {4}; tensile strength is 0 (Ctrl+Z undoes it).":
        "Creado «{0}»: c = {1}, phi = {2}. El ajuste solo vale para {3} {4}; la resistencia a tracción queda en 0 "
        "(Ctrl+Z lo deshace).",
    # ------------------------------------------------ spec 033: compact sidebar
    "expanded": "desplegada",
    "collapsed": "plegada",
    "1 value to correct": "1 valor que corregir",
    "{0} values to correct": "{0} valores que corregir",
    "Panel sections": "Secciones del panel",
    "Expand All": "Desplegar todo",
    "Collapse All": "Plegar todo",
    "Residual": "Residual",
    "Pick {0} from a table…": "Elegir {0} de una tabla…",
    "1 material": "1 material",
    "{0} materials": "{0} materiales",
    "same as peak": "igual al pico",
    "Show or fold the {0} section of the sidebar.": "Muestra o pliega la sección «{0}» del panel lateral.",
    "This criterion has no residual parameters.": "Este criterio no tiene parámetros residuales.",
    "Fold or unfold the sections of the sidebar; remembered for the next session.":
        "Pliega o despliega las secciones del panel lateral; se recuerda en la próxima sesión.",
    "Unfold every section of the sidebar.": "Despliega todas las secciones del panel lateral.",
    "Fold every section of the sidebar, leaving their headers and summaries.":
        "Pliega todas las secciones del panel lateral y deja sus cabeceras y resúmenes.",
    # spec 041: calibrated materials
    "Duplicate as Editable": "Duplicar como editable",
    "prediction interval {0} %": "intervalo de predicción del {0} %",
    "Calibrated from failure states: read only. Duplicate it to edit its parameters.": (
        "Calibrado a partir de estados de rotura: solo lectura. Duplíquelo para editar sus parámetros."
    ),
}
