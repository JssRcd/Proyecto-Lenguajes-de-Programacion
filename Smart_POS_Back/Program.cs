using Microsoft.EntityFrameworkCore; // <--- NECESARIO
using Smart_POS_Back.Data;         // <--- NECESARIO
using Smart_POS_Back.Services;     // <--- NECESARIO

var builder = WebApplication.CreateBuilder(args);

// 1. Agregar soporte para Controladores
builder.Services.AddControllers();
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();

// ============================================================
// AQUÍ ESTABA EL ERROR: ESTAS LÍNEAS SON VITALES
// ============================================================

// Leer la cadena de conexión del appsettings.json
var connectionString = builder.Configuration.GetConnectionString("DefaultConnection");

// Inyectar el contexto de la Base de Datos (MySQL)
builder.Services.AddDbContext<AppDbContext>(options =>
    options.UseMySql(connectionString, ServerVersion.AutoDetect(connectionString)));

// Registrar el servicio de Sockets en segundo plano
builder.Services.AddHostedService<SocketServerService>();

// ============================================================

var app = builder.Build();

// Configurar el pipeline HTTP
if (app.Environment.IsDevelopment())
{
    app.UseSwagger();
    app.UseSwaggerUI();
}

app.UseAuthorization();
app.MapControllers();
app.Run();