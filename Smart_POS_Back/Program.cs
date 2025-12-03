using Microsoft.EntityFrameworkCore;
using Smart_POS_Back.Data;
using Smart_POS_Back.Services;
// Nota: Si te marca error en los 'using' de arriba es normal
// porque aún no creamos las carpetas. Se arreglará en el siguiente paso.

var builder = WebApplication.CreateBuilder(args);

// 1. Agregar soporte para Controladores (IMPORTANTE para nuestra arquitectura)
builder.Services.AddControllers();
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();

// 2. Configurar MySQL (Lo haremos funcionar en breve)
var connectionString = builder.Configuration.GetConnectionString("DefaultConnection");
// Descomenta la siguiente línea cuando instalemos Pomelo y creemos AppDbContext:
// builder.Services.AddDbContext<AppDbContext>(options => options.UseMySql(connectionString, ServerVersion.AutoDetect(connectionString)));

// 3. Registrar el servicio de Sockets (Lo haremos funcionar en breve)
// builder.Services.AddHostedService<SocketServerService>();

var app = builder.Build();

// Configurar el pipeline HTTP
if (app.Environment.IsDevelopment())
{
    app.UseSwagger();
    app.UseSwaggerUI();
}

app.UseAuthorization();

// Mapear los controladores que crearemos
app.MapControllers();

app.Run();