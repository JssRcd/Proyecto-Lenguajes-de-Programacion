using System.Net;
using System.Net.Sockets;
using System.Text;

namespace Smart_POS_Back.Services;

public class SocketServerService : BackgroundService
{
    private TcpListener _listener;
    private readonly int _port = 8888; // Puerto donde escuchará el socket
    
    // REQUISITO: Sincronización. 
    // Usamos este objeto para bloquear (lock) recursos compartidos y evitar conflictos entre hilos.
    private static readonly object _lockLog = new object();

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        try
        {
            // Escuchar en cualquier IP de la máquina
            _listener = new TcpListener(IPAddress.Any, _port);
            _listener.Start();
            
            Console.WriteLine($"[Socket Server] Iniciado en puerto {_port}. Esperando clientes...");

            // Bucle principal: Mantiene el servicio vivo
            while (!stoppingToken.IsCancellationRequested)
            {
                // Esperar a que llegue un cliente (es asíncrono para no bloquear el servidor principal)
                var client = await _listener.AcceptTcpClientAsync(stoppingToken);
                
                // REQUISITO: Hilos.
                // Por cada cliente que llega, lanzamos un Hilo (Thread) dedicado.
                Thread clientThread = new Thread(HandleClient);
                clientThread.IsBackground = true; 
                clientThread.Start(client);
            }
        }
        catch (Exception ex)
        {
            Console.WriteLine($"[Socket Server] Error crítico: {ex.Message}");
        }
        finally
        {
            _listener?.Stop();
        }
    }

    // Lógica que ejecuta cada hilo individualmente
    private void HandleClient(object obj)
    {
        TcpClient client = (TcpClient)obj;
        NetworkStream stream = client.GetStream();
        byte[] buffer = new byte[1024];
        int bytesRead;

        // Identificador único para este hilo (para ver la multitarea en acción)
        int threadId = Thread.CurrentThread.ManagedThreadId;

        try
        {
            // Leer mensajes del cliente mientras esté conectado
            while ((bytesRead = stream.Read(buffer, 0, buffer.Length)) != 0)
            {
                string incomingMessage = Encoding.UTF8.GetString(buffer, 0, bytesRead);
                
                // REQUISITO: Sincronización (lock).
                // Si varios clientes mandan mensajes a la vez, el 'lock' asegura que 
                // se escriban en la consola uno por uno, sin mezclarse.
                lock (_lockLog)
                {
                    Console.ForegroundColor = ConsoleColor.Cyan;
                    Console.WriteLine($"[Hilo {threadId}] Mensaje Recibido: {incomingMessage}");
                    Console.ResetColor();
                }

                // Responder al cliente (Echo)
                byte[] response = Encoding.UTF8.GetBytes($"Servidor recibió tu mensaje: {incomingMessage}");
                stream.Write(response, 0, response.Length);
            }
        }
        catch (Exception ex)
        {
            Console.WriteLine($"[Hilo {threadId}] Error: {ex.Message}");
        }
        finally
        {
            client.Close();
            Console.WriteLine($"[Hilo {threadId}] Cliente desconectado.");
        }
    }
}